from sqlalchemy.orm import Session
from app.purchasing.quotations.supplier_quotation import repository
from fastapi import HTTPException, status
from app.purchasing.quotations.supplier_quotation.schemas import HeaderCreate, HeaderUpdate
from app.purchasing.quotations.request_for_quotation import repository as RFQrepository
from datetime import datetime, timezone
from app.systemadministration.currencies import repository as CurrRepository
from app.purchasing.payment_terms import repository as PaymentRepository
from app.purchasing.quotations.supplier_quotation.models import SupplierQuotation, SupplierQuotationLine
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as UOMRepository
from app.systemadministration.suppliers import repository as SupplierRepository
from decimal import Decimal
from app.purchasing.quotations.supplier_quotation.enums import Status
from app.purchasing.quotations.request_for_quotation.enums import ResponseStatus
from app.purchasing.quotations.request_for_quotation.enums import Status as RFQStatus
def get_supplier_quotations(db: Session):
    quotations = repository.get_supplier_quotations(db)
    if not quotations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Supplier Quotations were found")
    return quotations

def get_supplier_quotation_by_id(db: Session, quotation_id: int):
    quotation = repository.get_supplier_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Quotation ID is not found")
    return quotation

def create_supplier_quotation(db: Session, new_quotation: HeaderCreate):
    existing_quotation = repository.get_supplier_quotation_by_document_number(db, new_quotation.document_number)
    if existing_quotation is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier Quotation is already created")

    if not new_quotation.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier Quotation must have at least one line")

    rfq = RFQrepository.get_request_quotation_by_id(db, new_quotation.rfq_id)
    if rfq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Request For Quotation ID is not found")

    supplier = SupplierRepository.get_supplier_by_supplier_id(db, new_quotation.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")

    current_date = datetime.now(timezone.utc).date()
    if new_quotation.valid_until.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid Until date can not be before the current date")

    if new_quotation.quotation_date.date() < current_date or new_quotation.quotation_date.date() > new_quotation.valid_until.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quotation date can not be before current date or after valid until date.")

    currency = CurrRepository.get_currency_by_id(db, new_quotation.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    payment_term = PaymentRepository.get_payment_term_by_id(db, new_quotation.payment_terms_id)
    if payment_term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Term ID is not found")
    if not payment_term.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Payment Term ID is inactive")

    if new_quotation.tax_rate < Decimal("0") or new_quotation.tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate can not be negative or greater than 100.00")

    subtotal_amount = Decimal("0.00")
    total_discount_amount = Decimal("0.00")
    total_tax_amount = Decimal("0.00")

    prepared_lines: list[dict] = []
    for line in new_quotation.lines:
        item = itemRepository.get_item_by_id(db, line.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

        uom = UOMRepository.get_uom_by_id(db, line.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

        if line.quantity <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity must be greater than Zero")

        if line.conversion_factor <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor can not be negative")

        if line.unit_price < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price can not be negative")

        if line.discount_amount is not None and line.discount_amount < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount can not be less than Zero")

        if line.discount_percentage is not None and (line.discount_percentage < Decimal("0") or line.discount_percentage > Decimal("100")):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount Percentage can not be less than zero or greater than 100.00")

        if line.delivery_date.date() < current_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date can not be in the past")

        if line.delivery_date > new_quotation.valid_until:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date can not be after valid until date")

        if line.delivery_date < new_quotation.quotation_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date can not be before the quotation date")

        if line.discount_amount is not None and line.discount_percentage is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Can not enter both discount amount and discount percentage")

        gross_amount = Decimal(line.quantity) * line.unit_price
        dsc_amount = Decimal("0.00")
        dsc_percentage: Decimal | None = None

        if line.discount_percentage is not None:
            dsc_amount = gross_amount * (line.discount_percentage/Decimal("100"))
            dsc_percentage = line.discount_percentage
        elif line.discount_amount is not None:
            dsc_amount = line.discount_amount
            dsc_percentage = (dsc_amount/gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")
        
        stock_qty = Decimal(line.quantity) * line.conversion_factor
        net_amount = gross_amount - dsc_amount
        tax_amount = net_amount * (new_quotation.tax_rate/Decimal("100"))
        line_total = net_amount + tax_amount
    
        subtotal_amount += gross_amount
        total_discount_amount += dsc_amount
        total_tax_amount += tax_amount

        prepared_lines.append(
            {
                "item_id": line.item_id,
                "supplier_item_code": line.supplier_item_code,
                "quantity": line.quantity,
                "uom_id": line.uom_id,
                "conversion_factor": line.conversion_factor,
                "stock_quantity": stock_qty,
                "unit_price": line.unit_price,
                "discount_percentage": dsc_percentage,
                "discount_amount": dsc_amount,
                "tax_amount": tax_amount,
                "line_total": line_total,
                "delivery_date": line.delivery_date
            }
        )

    grand_total = subtotal_amount - total_discount_amount + total_tax_amount
    new_data = {
        "document_number": new_quotation.document_number,
        "rfq_id": new_quotation.rfq_id,
        "supplier_id": new_quotation.supplier_id,
        "quotation_date": new_quotation.quotation_date,
        "valid_until": new_quotation.valid_until,
        "currency_id": new_quotation.currency_id,
        "payment_terms_id": new_quotation.payment_terms_id,
        "status": Status.DRAFT.value,
        "remarks": new_quotation.remarks,
        "tax_rate": new_quotation.tax_rate,
        "subtotal_amount": subtotal_amount,
        "total_discount_amount": total_discount_amount,
        "total_tax_amount": total_tax_amount,
        "grand_total": grand_total
    }

    return repository.create_supplier_quotation(db, new_data, prepared_lines)

def submit_supplier_quotation(db: Session, quotation_id: int, rejected: bool = False):
    quotation = repository.get_supplier_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Quotation ID is not found")

    if quotation.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only draft supplier quotations can be submitted")

    request_for_quotation = RFQrepository.get_request_quotation_by_id(db, quotation.rfq_id)
    if request_for_quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Request For Quotation ID is not found")

    rfq_supplier = None
    for row in request_for_quotation.rfq_supplier:
        if row.supplier_id == quotation.supplier_id:
            rfq_supplier = row
            break   
    if rfq_supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier is not invited to thie request for quotation")

    rfq_supplier.remarks = quotation.remarks
    rfq_supplier.sent_at = datetime.now(timezone.utc)
    rfq_supplier.response_status = (ResponseStatus.DECLINED.value if rejected else ResponseStatus.RESPONDED.value)
    quotation.status = Status.REJECTED.value if rejected else Status.SUBMITTED.value
    total_suppliers = len(request_for_quotation.rfq_supplier)
    responded_suppliers = 0
    for supp in request_for_quotation.rfq_supplier:
        if supp.response_status in (ResponseStatus.RESPONDED.value, ResponseStatus.DECLINED.value):
            responded_suppliers += 1
        if total_suppliers > 0 and responded_suppliers == total_suppliers:
            request_for_quotation.status = RFQStatus.QUOTED.value
        elif total_suppliers > 0 and responded_suppliers < total_suppliers:
            request_for_quotation.status = RFQStatus.PARTIAL.value
    db.commit()
    db.refresh(quotation)
    db.refresh(request_for_quotation)
    return quotation

def cancel_supplier_quotation(db: Session, quotation_id: int):
    quotation = repository.get_supplier_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Quotation ID is not found")
    
    if quotation.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier Quotation is already cancelled")
    
    quotation.status = Status.CANCELLED.value

    db.commit()
    db.refresh(quotation)
    return quotation

def update_supplier_quotation(db: Session, quotation_id: int, update_quotation: HeaderUpdate):
    quotation = repository.get_supplier_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Supplier Quotation ID is not found")

    if quotation.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only draft supplier quotation can be edited")

    update_data = update_quotation.model_dump(exclude_unset=True)
    new_lines = update_data.pop("lines", None)

    for key, value in update_data.items():
        setattr(quotation, key, value)

    if quotation.rfq_id is not None:
        rfq = RFQrepository.get_request_quotation_by_id(db, quotation.rfq_id)
        if rfq is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request for quotation ID is not found")

    supplier = SupplierRepository.get_supplier_by_supplier_id(db, quotation.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Supplier ID is not found")

    current_date = datetime.now(timezone.utc).date()
    valid_until_date = quotation.valid_until.date() if isinstance(quotation.valid_until, datetime) else quotation.valid_until
    quotation_date = quotation.quotation_date.date() if isinstance(quotation.quotation_date, datetime) else quotation.quotation_date

    if valid_until_date < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valid until date can not be in the past")

    if quotation_date < current_date or quotation_date > valid_until_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quotation date can not be in the past or after valid until date")

    currency = CurrRepository.get_currency_by_id(db, quotation.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Currency ID is inactive")

    payment_term = PaymentRepository.get_payment_term_by_id(db, quotation.payment_terms_id)
    if payment_term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Payment Term ID is not found")
    if not payment_term.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Payment Term ID is inactive")

    if quotation.tax_rate < Decimal("0") or quotation.tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Tax rate can not be negative or higher than 100%")

    prepared_lines: list[dict] | None = None
    if new_lines is not None:
        if not new_lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Supplier Quotation must at least have one line")

        subtotal_amount = Decimal("0.00")
        total_discount_amount = Decimal("0.00")
        total_tax_amount = Decimal("0.00")
        prepared_lines = []

        for line in update_quotation.lines:
            if (
                line.item_id is None
                or line.uom_id is None
                or line.quantity is None
                or line.conversion_factor is None
                or line.unit_price is None
                or line.delivery_date is None
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Missing field is required")

            item = itemRepository.get_item_by_id(db, line.item_id)
            if item is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Item ID is not found")
            if not item.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Item ID is inactive")

            uom = UOMRepository.get_uom_by_id(db, line.uom_id)
            if uom is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="UOM ID is not found")
            if not uom.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="UOM ID is inactive")

            if line.quantity <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Quantity must be greater than zero")

            if line.conversion_factor <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Conversion Factor must be greater than zero")

            if line.unit_price < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Unit Price can not be negative")

            if line.discount_amount is not None and line.discount_amount < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Discount amount can not be negative")

            if line.discount_percentage is not None and (line.discount_percentage < Decimal("0" )or line.discount_percentage > Decimal("100")):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Discount percentage can not be negative or higher than 100%")

            if line.discount_percentage is not None and line.discount_amount is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Can not enter both discount amount and discount percentage")

            delivery_date = line.delivery_date.date() if isinstance(line.delivery_date, datetime) else line.delivery_date

            if delivery_date < current_date:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Delivery date can not be in the past")

            if line.delivery_date > quotation.valid_until:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Delivery date can not be after the valid until date")

            if line.delivery_date < quotation.quotation_date:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Delivery date can not be before the quotation date")

            gross_amount = Decimal(line.quantity) * line.unit_price
            dsc_amount = Decimal("0.00")
            dsc_percentage: Decimal | None = None

            if line.discount_percentage is not None:
                dsc_amount = gross_amount * (line.discount_percentage / Decimal("100"))
                dsc_percentage = line.discount_percentage
            elif line.discount_amount is not None:
                dsc_amount = line.discount_amount
                dsc_percentage = (dsc_amount / gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

            stock_qty = Decimal(line.quantity) * line.conversion_factor
            net_amount = gross_amount - dsc_amount
            tax_amount = net_amount * (quotation.tax_rate / Decimal("100"))
            line_total = net_amount + tax_amount

            subtotal_amount += gross_amount
            total_discount_amount += dsc_amount
            total_tax_amount += tax_amount

            prepared_lines.append(
                {
                    "item_id": line.item_id,
                    "supplier_item_code": line.supplier_item_code,
                    "quantity": line.quantity,
                    "uom_id": line.uom_id,
                    "conversion_factor": line.conversion_factor,
                    "stock_quantity": stock_qty,
                    "unit_price": line.unit_price,
                    "discount_percentage": dsc_percentage,
                    "discount_amount": dsc_amount,
                    "tax_amount": tax_amount,
                    "line_total": line_total,
                    "delivery_date": line.delivery_date,
                }
            )

        quotation.subtotal_amount = subtotal_amount
        quotation.total_discount_amount = total_discount_amount
        quotation.total_tax_amount = total_tax_amount
        quotation.grand_total = subtotal_amount - total_discount_amount + total_tax_amount

    return repository.update_supplier_quotation(db, quotation, prepared_lines)