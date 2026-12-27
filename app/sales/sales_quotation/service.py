from app.sales.sales_quotation import repository
from app.systemadministration.customers import repository as customerRepository
from app.sales.price_lists import repository as plRepository
from app.systemadministration.currencies import repository as currRepository
from app.sales.sales_payment_terms import repository as sptRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as uomRepository
from app.inventory.warehouses import repository as warehouseRepository
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.sales.sales_quotation.schemas import HeaderCreate, HeaderUpdate
from datetime import datetime, timezone
from decimal import Decimal
from app.sales.sales_quotation.enums import Status
from app.sales.sales_quotation.models import SalesQuotation
from app.sales.sales_order.enums import Status as soStatus
from app.sales.sales_order import service as soService
from app.sales.sales_order.schemas import LineCreate as soLineCreate
from app.sales.sales_order.schemas import HeaderCreate as soHeaderCreate

def expired_status(quotation: SalesQuotation) -> bool:
    current_date = datetime.now(timezone.utc).date()
    valid_until = quotation.valid_until.date() if isinstance(quotation.valid_until, datetime) else quotation.valid_until

    if valid_until < current_date and quotation.status != Status.EXPIRED.value:
        quotation.status = Status.EXPIRED.value
        return True
    return False


def get_sales_quotations(db: Session):
    quotations = repository.get_sales_quotations(db)
    if not quotations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Sales Quotations were found")
   
    expired_quotations = [quo for quo in quotations if expired_status(quo)]
    if expired_quotations:
        db.commit()
        for quo in expired_quotations:
            db.refresh(quo)
    return quotations

def get_sales_quotation_by_id(db: Session, quotation_id: int):
    quotation = repository.get_sales_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")
    if expired_status(quotation):
        db.commit()
        db.refresh(quotation)
    return quotation

def get_sales_quotations_by_customer_id(db: Session, customer_id: int):
    quotations = repository.get_sales_quotations_by_customer_id(db, customer_id)
    if not quotations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID does not have a Sales Quotation")
    expired_quotations = [quo for quo in quotations if expired_status(quo)]
    if expired_quotations:
        db.commit()
        for quo in expired_quotations:
            db.refresh(quo)
    return quotations

def get_sales_quotations_by_item_id(db: Session, item_id: int):
    quotations = repository.get_sales_quotations_by_item_id(db, item_id)
    if not quotations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID does not have a Sales Quotation")
    expired_quotations = [quo for quo in quotations if expired_status(quo)]
    if expired_quotations:
        db.commit()
        for quo in expired_quotations:
            db.refresh(quo)
    return quotations

def get_sales_quotations_by_warehouse_id(db: Session, warehouse_id: int):
    quotations = repository.get_sales_quotations_by_warehouse_id(db, warehouse_id)
    if not quotations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID does not have a Sales Quotation")
    expired_quotations = [quo for quo in quotations if expired_status(quo)]
    if expired_quotations:
        db.commit()
        for quo in expired_quotations:
            db.refresh(quo)
    return quotations

def create_sales_quotation(db: Session, new_quotation: HeaderCreate):
    existing_quotation = repository.get_sales_quotation_by_document_number(db, new_quotation.document_number)
    if existing_quotation is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation already exists")

    customer = customerRepository.get_customer_profile_by_id(db, new_quotation.customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    current_date = datetime.now(timezone.utc).date()
    if new_quotation.valid_until.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid until date cannot be in the past")
    if new_quotation.valid_until.date() < new_quotation.quotation_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid until date cannot be before quotation date")

    currency = currRepository.get_currency_by_id(db, new_quotation.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currencty ID is inactive")

    price_list = plRepository.get_price_list_by_id(db, new_quotation.price_list_id)
    if price_list is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
    if not price_list.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    payment_term = sptRepository.get_payment_term_by_id(db, new_quotation.payment_terms_id)
    if payment_term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Terms ID is not found")
    if not payment_term.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Terms ID is inactive")

    if new_quotation.tax_rate < Decimal("0") or new_quotation.tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate must be only between 0 and 100")

    subtotal_amount = Decimal("0")
    total_discount_amount = Decimal("0")
    total_tax_amount = Decimal("0")
    grand_total = Decimal("0")

    prepared_lines: list[dict] = []
    for line in new_quotation.lines:
        item = itemRepository.get_item_by_id(db, line.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

        if line.quantity < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity cannot be negative")

        uom = uomRepository.get_uom_by_id(db, line.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

        if line.conversion_factor <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor must be positive")

        if line.unit_price is None:
            item_price = plRepository.resolve_item_price(
                db,
                item_id = line.item_id,
                price_list_id=new_quotation.price_list_id,
                uom_id = line.uom_id,
                quantity = line.quantity,
                as_of = new_quotation.quotation_date or datetime.now(timezone.utc)
            )
            if item_price is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No active, non-expired Item Price matches this item, price list, UOM, and quantity")
            unit_price = item_price.price
        else:
            unit_price = line.unit_price

        gross_amount = line.quantity * unit_price
        dsc_amount = Decimal("0.00")
        dsc_percentage = Decimal("0.00")

        if line.discount_percentage is not None and line.discount_amount is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot specify both discount percentage and discount amount on the same time")

        if line.discount_percentage is not None:
            dsc_percentage = line.discount_percentage
            if dsc_percentage < Decimal("0") or dsc_percentage > Decimal("100.00"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")

        elif line.discount_amount is not None:
            dsc_amount = line.discount_amount
            if dsc_amount < Decimal("0") or dsc_amount > gross_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount must be between 0 and gross amount")
            dsc_percentage = (dsc_amount / gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

        tax_rate = line.tax_rate if line.tax_rate is not None else new_quotation.tax_rate
        if tax_rate < Decimal("0") or tax_rate > Decimal("100"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate must be between 0 and 100")

        warehouse = None
        if line.warehouse_id is not None:
            warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
            if warehouse is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
            if not warehouse.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")
            warehouse = line.warehouse_id

        stock_qty = line.quantity * line.conversion_factor
        net_amount = gross_amount - dsc_amount
        tax_amount = net_amount * (tax_rate/Decimal("100"))
        line_total = net_amount + tax_amount

        subtotal_amount += gross_amount
        total_discount_amount += dsc_amount
        total_tax_amount += tax_amount

        prepared_lines.append(
            {
                "item_id": line.item_id,
                "description": line.description,
                "quantity": line.quantity,
                "uom_id": line.uom_id,
                "conversion_factor": line.conversion_factor,
                "stock_quantity": stock_qty,
                "unit_price": unit_price,
                "discount_percentage": dsc_percentage,
                "discount_amount": dsc_amount,
                "tax_rate": tax_rate,
                "tax_amount": tax_amount,
                "line_total": line_total,
                "warehouse_id": warehouse
            }
        )

    grand_total = subtotal_amount - total_discount_amount + total_tax_amount
    new_data = {
        "document_number": new_quotation.document_number,
        "customer_id": new_quotation.customer_id,
        "quotation_date": new_quotation.quotation_date,
        "valid_until": new_quotation.valid_until,
        "currency_id": new_quotation.currency_id,
        "price_list_id": new_quotation.price_list_id,
        "payment_terms_id": new_quotation.payment_terms_id,
        "billing_address": new_quotation.billing_address,
        "shipping_address": new_quotation.shipping_address,
        "status": Status.DRAFT.value,
        "subtotal_amount": subtotal_amount,
        "total_tax_amount": total_tax_amount,
        "total_discount_amount": total_discount_amount,
        "grand_total": grand_total,
        "tax_rate": new_quotation.tax_rate,
        "created_by": "System",
        "submitted_at": None
    }
    return repository.create_sales_quotation(db, new_data, prepared_lines)

def submit_sales_quotation(db: Session, quotation_id: int):
    quotation = repository.get_sales_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")

    quotation.submitted_at = datetime.now(timezone.utc)

    if quotation.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation must be draft to get submitted")
    if not quotation.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation msut have at least one line item")
    
    quotation.status = Status.SENT.value
    quotation.submitted_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(quotation)
    return quotation

def cancel_sales_quotation(db: Session, quotation_id: int):
    quotation = repository.get_sales_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")

    if quotation.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation is already cancelled")

    quotation.status = Status.CANCELLED.value

    db.commit()
    db.refresh(quotation)
    return quotation

def update_sales_quotation(db: Session, quotation_id: int, update_quotation: HeaderUpdate):
    quotation = repository.get_sales_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")

    update_data = update_quotation.model_dump(exclude_unset=True)
    lines_data = update_data.pop("lines", None)
    for key, value in update_data.items():
        setattr(quotation, key, value)

    if quotation.customer_id is not None:
        customer = customerRepository.get_customer_profile_by_id(db, quotation.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID does not have a Sales Quotation")

    current_date = datetime.now(timezone.utc).date()
    valid_until = quotation.valid_until.date() if isinstance(quotation.valid_until, datetime) else quotation.valid_until
    quotation_date = quotation.quotation_date.date() if isinstance(quotation.quotation_date, datetime) else quotation.quotation_date

    if valid_until is not None and valid_until < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid until date cannot be in the past")
    if valid_until is not None and quotation_date is not None and valid_until < quotation_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid until date cannot be before quotation date")

    if quotation.currency_id is not None:
        currency = currRepository.get_currency_by_id(db, quotation.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    if quotation.price_list_id is not None:
        price_list = plRepository.get_price_list_by_id(db, quotation.price_list_id)
        if price_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
        if not price_list.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    if quotation.payment_terms_id is not None:
        payment_term = sptRepository.get_payment_term_by_id(db, quotation.payment_terms_id)
        if payment_term is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Terms ID is not found")
        if not payment_term.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Terms ID is inactive")

    tax_rate = quotation.tax_rate if quotation.tax_rate is not None else Decimal("0.00")
    if tax_rate < Decimal("0") or tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate must be between 0 and 100")

    prepared_lines: list[dict] | None = None
    if lines_data is not None:
        if not lines_data or not update_quotation.lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation must have at least one line")

        subtotal_amount = Decimal("0")
        total_discount_amount = Decimal("0")
        total_tax_amount = Decimal("0")
        prepared_lines = []

        for line in update_quotation.lines:
            if (
                line.item_id is None
                or line.quantity is None
                or line.uom_id is None
                or line.conversion_factor is None
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing fields are required")
            if line.item_id is not None:
                item = itemRepository.get_item_by_id(db, line.item_id)
                if item is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
                if not item.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

            if line.quantity is not None and line.quantity < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity cannot be negative")

            if line.uom_id is not None:
                uom = uomRepository.get_uom_by_id(db, line.uom_id)
                if uom is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
                if not uom.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

            if line.conversion_factor is not None and line.conversion_factor <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor must be positive")

            if line.unit_price is None:
                item_price = plRepository.resolve_item_price(
                    db,
                    item_id = line.item_id,
                    price_list_id=quotation.price_list_id,
                    uom_id = line.uom_id,
                    quantity = line.quantity,
                    as_of = quotation.quotation_date or datetime.now(timezone.utc)
                )
                if item_price is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No active, non-expired Item Price matches this item, price list, UOM, and quantity")
                unit_price = item_price.price
            else:
                unit_price = line.unit_price

            if line.discount_percentage is not None and line.discount_amount is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot implement discount percentage and discount amount at the same time")

            if line.discount_percentage is not None and (line.discount_percentage < Decimal("0") or line.discount_percentage > Decimal("100")):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")

            gross_amount = Decimal(line.quantity) * unit_price
            dsc_amount = Decimal("0.00")
            dsc_percentage: Decimal | None = None

            if line.discount_percentage is not None:
                dsc_amount = gross_amount * (line.discount_percentage/Decimal("100"))
                dsc_percentage = line.discount_percentage
            elif line.discount_amount is not None:
                dsc_amount = line.discount_amount
                dsc_percentage = (dsc_amount/gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

            if line.tax_rate is not None:
                tax_rate = line.tax_rate if line.tax_rate else quotation.tax_rate
                if tax_rate < Decimal("0") or tax_rate > Decimal("100"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate must be between 0 and 100")

            warehouse = None
            if line.warehouse_id is not None:
                warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
                if warehouse is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
                if not warehouse.is_active:
                    raise HTTPException(status_code = status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")
                warehouse = line.warehouse_id

            stock_qty = line.quantity * line.conversion_factor
            net_amount = gross_amount - dsc_amount
            tax_amount = net_amount * (tax_rate/Decimal("100"))
            line_total = net_amount + tax_amount

            subtotal_amount += gross_amount
            total_discount_amount += dsc_amount
            total_tax_amount += tax_amount

            prepared_lines.append(
                {
                    "item_id": line.item_id,
                    "description": line.description,
                    "quantity": line.quantity,
                    "uom_id": line.uom_id,
                    "conversion_factor": line.conversion_factor,
                    "stock_quantity": stock_qty,
                    "unit_price": unit_price,
                    "discount_percentage": dsc_percentage,
                    "discount_amount": dsc_amount,
                    "tax_rate": tax_rate,
                    "tax_amount": tax_amount,
                    "line_total": line_total,
                    "warehouse_id": warehouse
                }
            )

        quotation.status = Status.REVISED.value
        quotation.subtotal_amount = subtotal_amount
        quotation.total_tax_amount = total_tax_amount
        quotation.total_discount_amount = total_discount_amount
        quotation.grand_total = subtotal_amount - total_discount_amount + total_tax_amount

    return repository.update_sales_quotation(db, quotation, prepared_lines)
    
    
def accept_sales_quotation(db: Session, quotation_id: int):
    quotation = repository.get_sales_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")

    if quotation.status != Status.SENT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only Sent quotations can be accepted/rejected")

    quotation.status = Status.ACCEPTED.value

    db.commit()
    db.refresh(quotation)
    return quotation

def reject_sales_quotation(db: Session, quotation_id: int):
    quotation = repository.get_sales_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")

    if quotation.status != Status.SENT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only Sent quotations can be accepted/rejected")

    quotation.status = Status.REJECTED.value

    db.commit()
    db.refresh(quotation)
    return quotation

def create_order_from_quotation(db: Session, quotation_id: int):
    quotation = repository.get_sales_quotation_by_id(db, quotation_id)
    if quotation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")
    if not quotation.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation must have at least one line")
    if quotation.status == Status.REJECTED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation is rejected")
    if quotation.status != Status.ACCEPTED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation must be accepted to convert")
    order_date = datetime.now(timezone.utc)
    delivery_date = order_date

    for line in quotation.lines:
        lines: list[soLineCreate] = [
            soLineCreate(
                sales_quotation_line_id = line.id,
                item_id=line.item_id,
                description=line.description,
                quantity=line.quantity,
                uom_id=line.uom_id,
                conversion_factor=line.conversion_factor,
                unit_price=line.unit_price,
                discount_percentage=line.discount_percentage,
                discount_amount=line.discount_amount,
                tax_rate=line.tax_rate,
                warehouse_id=line.warehouse_id,
                delivery_date=delivery_date
            )
        ]

        header_create = soHeaderCreate(
            document_number=quotation.document_number,
            customer_id=quotation.customer_id,
            price_list_id=quotation.price_list_id,
            sales_quotation_id=quotation.id,
            order_date = order_date,
            delivery_date = delivery_date,
            currency_id = quotation.currency_id,
            payment_terms_id=quotation.payment_terms_id,
            billing_address=quotation.billing_address,
            shipping_address=quotation.shipping_address,
            tax_rate=quotation.tax_rate,
            remarks=f"Converted from Sales Quotation",
            lines = lines
        )
        return soService.create_sales_order(db, header_create)