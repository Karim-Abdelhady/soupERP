from sqlalchemy.orm import Session
from app.purchasing.purchase_invoice import repository
from app.purchasing.purchase_invoice.enums import Status
from datetime import datetime, timezone, timedelta
from fastapi import HTTPException, status
from app.purchasing.purchase_invoice.schemas import HeaderCreate, HeaderUpdate
from app.systemadministration.suppliers import repository as suppRepository
from app.purchasing.purchase_order import repository as poRepository
from app.purchasing.purchase_receipt import repository as prRepository
from app.systemadministration.currencies import repository as currRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as uomRepository
from app.purchasing.payment_terms import repository as ptRepository
from decimal import Decimal
from app.purchasing.purchase_order.enums import Status as poStatus
from app.purchasing.purchase_receipt.enums import Status as prStatus
from app.purchasing.supplier_item import repository as siRepository


def get_purchase_invoices(db: Session):
    invoices = repository.get_purchase_invoices(db)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Purchase Invoices were created")
    return invoices

def get_purchase_invoice_by_id(db: Session, invoice_id: int):
    invoice = repository.get_purchase_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")
    return invoice

def get_purchase_invoices_by_item_id(db: Session, item_id: int):
    invoices = repository.get_purchase_invoices_by_item_id(db, item_id)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not associated with a Purchase Invoice")
    return invoices

def get_purchase_invoices_by_purchase_receipt_id(db: Session, receipt_id: int):
    invoices = repository.get_purchase_invoices_by_purchase_receipt_id(db, receipt_id)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not linked to a Purchase Invoice")
    return invoices

def get_purchase_invoices_by_purchase_order_id(db: Session, order_id: int):
    invoices = repository.get_purchase_invoices_by_purchase_order_id(db, order_id)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order ID is not linked to a Purchase Invoice")
    return invoices

def create_purchase_invoice(db: Session, new_order: HeaderCreate):
    existing_invoice = repository.get_purchase_invoice_by_documet_number(db, new_order.document_number)
    if existing_invoice is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice already exists")

    supplier = suppRepository.get_supplier_by_supplier_id(db, new_order.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")

    purchase_order = None
    if new_order.purchase_order_id is not None:
        purchase_order = poRepository.get_purchase_order_by_id(db, new_order.purchase_order_id)
        if purchase_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order ID is not found")

    purchase_receipt = None
    if new_order.purchase_receipt_id is not None:
        purchase_receipt = prRepository.get_purchase_receipt_by_id(db, new_order.purchase_receipt_id)
        if purchase_receipt is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")

    current_date = datetime.now(timezone.utc).date()

    if new_order.invoice_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Invoice Data can not be in the past")

    if new_order.due_date.date() < new_order.invoice_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Due date can not be beofre the invoice date")
    
    currency = currRepository.get_currency_by_id(db, new_order.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    if new_order.tax_rate < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate can not be negative")

    payment_term = ptRepository.get_payment_term_by_id(db, new_order.payment_term_id)
    if payment_term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Term ID is not found")
    
    if not new_order.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice must have at least one line")
    
    subtotal_amount = Decimal("0.00")
    total_discount_amount = Decimal("0.00")
    total_tax_amount = Decimal("0.00")
    grand_total = Decimal("0.00")
    outstanding_amount = Decimal("0.00")\

    if new_order.due_date is not None:
        due_date = new_order.due_date
    else:
        due_days = getattr(payment_term, "due_days", None)
        if due_days is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Payment Term does not define due_days and no due_date was provided")
        due_date = new_order.invoice_date + timedelta(days=int(due_days))

    prepared_lines: list[dict] = []
    for line in new_order.lines:
        po_line = None
        if line.purchase_order_line_id is not None:
            po_line = poRepository.get_purchase_order_line_by_id(db, line.purchase_order_line_id)
            if po_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order Line ID is not found")
            if new_order.purchase_order_id is not None and po_line.purchase_order_id != new_order.purchase_order_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order Line does not belong to the selected Purchase Order")

        pr_line = None
        if line.purchase_receipt_line_id is not None:
            pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
            if pr_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt Line ID is not found")
            if new_order.purchase_receipt_id is not None and pr_line.purchase_receipt_id != new_order.purchase_receipt_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line does not belong to the selected Purchase Receipt")

        item = itemRepository.get_item_by_id(db, line.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

        uom = uomRepository.get_uom_by_id(db, line.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

        if line.quantity < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity can not be negative")

        if line.conversion_factor <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor can not be zero or negative")

        if line.unit_price < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price can not be negative")

        if line.discount_amount is not None and line.discount_amount < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Discount Amount can not be negative")

        if line.discount_percentage is not None and (line.discount_percentage < Decimal("0") or line.discount_percentage > Decimal("100")):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Discount Percentage can not be negative or higher than 100%")

        if line.discount_percentage is not None and line.discount_amount is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Discount percentage and discount amount can not be entered once")

        gross_amount = Decimal(line.quantity) * Decimal(line.unit_price)
        dsc_amount = Decimal("0.00")
        dsc_percentage: Decimal | None = None

        if line.discount_percentage is not None:
            dsc_amount = gross_amount * (line.discount_percentage / Decimal("100"))
            dsc_percentage = line.discount_percentage
        elif line.discount_amount is not None:
            dsc_amount = line.discount_amount
            dsc_percentage = (dsc_amount / gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

        net_amount = gross_amount - dsc_amount
        tax_amount = net_amount * (new_order.tax_rate/Decimal("100"))
        line_total = net_amount + tax_amount
        
        subtotal_amount += gross_amount
        total_discount_amount += dsc_amount
        total_tax_amount += tax_amount

        prepared_lines.append(
            {
                "purchase_order_line_id": po_line.id if po_line is not None else None,
                "purchase_receipt_line_id": pr_line.id if pr_line is not None else None,
                "item_id": line.item_id,
                "description": line.description,
                "quantity": line.quantity,
                "uom_id": line.uom_id,
                "conversion_factor": line.conversion_factor,
                "unit_price": line.unit_price,
                "discount_percentage": dsc_percentage,
                "discount_amount": dsc_amount,
                "tax_amount": tax_amount,
                "line_total": line_total
            }
        )

    grand_total = subtotal_amount - total_discount_amount + total_tax_amount
    outstanding_amount = grand_total

    new_data = {
        "document_number": new_order.document_number,
        "supplier_invoice_number": new_order.supplier_invoice_number,
        "supplier_id": new_order.supplier_id,
        "purchase_order_id": new_order.purchase_order_id,
        "purchase_receipt_id": new_order.purchase_receipt_id,
        "payment_term_id": new_order.payment_term_id,
        "invoice_date": new_order.invoice_date,
        "due_date": due_date,
        "currency_id": new_order.currency_id,
        "tax_rate": new_order.tax_rate,
        "status": Status.DRAFT.value,
        "subtotal_amount": subtotal_amount,
        "total_discount_amount": total_discount_amount,
        "total_tax_amount": total_tax_amount,
        "grand_total": grand_total,
        "outstanding_amount": outstanding_amount,
    }
    return repository.create_purchase_invoice(db, new_data, prepared_lines)

def submit_purchase_invoice(db: Session, invoice_id: int):
    invoice = repository.get_purchase_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")

    if invoice.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft puchase invoice cant be submitted")

    touched_po_ids: set[int] = set()
    touched_pr_ids: set[int] = set()

    for line in invoice.lines:
        qty = Decimal(line.quantity)
        price = Decimal(line.unit_price)

        po_line = None
        if line.purchase_order_line_id is not None:
            po_line = poRepository.get_purchase_order_line_by_id(db, line.purchase_order_line_id)
            if po_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Purchase Order Line is not found")

        pr_line = None
        if line.purchase_receipt_line_id is not None:
            pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
            if pr_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Purchase Receipt Line is not found")

        if pr_line is not None:
            accepted_qty = Decimal(pr_line.accepted_quantity)
            pr_price = Decimal(pr_line.unit_price)

            if qty > accepted_qty:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invoice quantity is less than Purchase Receipt accepted quantity")

            if price != pr_price:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invoice Price is not equal to Purchase Receipt price")

            current_pr_invoiced = Decimal(getattr(pr_line, "invoiced_qty", None) or Decimal("0.00"))
            if current_pr_invoiced + qty > accepted_qty:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Total invoiced quantity exceeds Purchase Receipt accepted quantity")
            if hasattr(pr_line, "invoiced_qty"):
                pr_line.invoiced_qty = current_pr_invoiced + qty
            touched_pr_ids.add(pr_line.purchase_receipt_id)

        if po_line is not None:
            po_qty = Decimal(po_line.quantity)
            po_price = Decimal(po_line.unit_price)

            if qty > po_qty:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invoice quantity is more than purchase order quantity")

            if price != po_price:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invoice price is not equal to purchase order price")

            current_po_invoiced = Decimal(getattr(po_line, "invoiced_qty", None) or Decimal("0.00"))
            if current_po_invoiced + qty > po_qty:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Total invoiced quantity exceeds Purchase Order quantity")
            po_line.invoiced_qty = current_po_invoiced + qty
            touched_po_ids.add(po_line.purchase_order_id)

        if po_line is not None and pr_line is not None:
            if Decimal(po_line.unit_price) != Decimal(pr_line.unit_price):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order unit price does not match purchase receipt unit price")
        supp_item = siRepository.get_supplier_item_by_supplier_and_item(db, supplier_id=invoice.supplier_id, item_id = line.item_id)
        if supp_item is not None:
            supp_item.last_purchase_price = Decimal(str(price))

    if invoice.purchase_order_id is not None:
        touched_po_ids.add(invoice.purchase_order_id)
    if invoice.purchase_receipt_id is not None:
        touched_pr_ids.add(invoice.purchase_receipt_id)

    for po_id in touched_po_ids:
        purchase_order = poRepository.get_purchase_order_by_id(db, po_id)
        if purchase_order is not None and purchase_order.lines:
            all_billed = True
            for po_line in purchase_order.lines:
                billed_qty = Decimal(po_line.quantity or Decimal("0.00"))
                if billed_qty < Decimal(po_line.quantity):
                    all_billed = False
                    break
            purchase_order.status = poStatus.COMPLETED.value if all_billed else poStatus.PARTIAL_BILLED.value

    for pr_id in touched_pr_ids:
        purchase_receipt = prRepository.get_purchase_receipt_by_id(db, pr_id)
        if purchase_receipt is not None and purchase_receipt.lines:
            all_billed = True
            for pr_line in purchase_receipt.lines:
                billed_qty = Decimal(getattr(pr_line, "invoiced_qty", None) or Decimal("0.00"))
                target_qty = Decimal(pr_line.accepted_quantity)
                if billed_qty < target_qty:
                    all_billed = False
                    break
                purchase_receipt.status = prStatus.BILLED.value if all else prStatus.PARTIALLY_BILLED.value
                
    invoice.status = Status.SUBMITTED.value if hasattr(Status, "SUBMITTED") else Status.SUBMITTED.value

    db.commit()
    db.refresh(invoice)
    return invoice

def cancel_purchase_invoice(db: Session, invoice_id: int):
    invoice = repository.get_purchase_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")

    if invoice.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice is already cancelled")

    invoice.status = Status.CANCELLED.value

    db.commit()
    db.refresh(invoice)
    return invoice

def update_purchase_invoice(db: Session, invoice_id: int, update_invoice: HeaderUpdate):
    invoice = repository.get_purchase_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")

    if invoice.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft purchase invoices can be updated")

    update_data = update_invoice.model_dump(exclude_unset=True)
    new_lines = update_invoice.pop("lines", None)

    for key, value in update_data.items():
        setattr(invoice, key, value)

    supplier = suppRepository.get_supplier_by_supplier_id(db, update_invoice.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")

    purchase_order = None
    if update_invoice.purchase_order_id is not None:
        purchase_order = poRepository.get_purchase_order_by_id(db, update_invoice.purchase_order_id)
        if purchase_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order ID is not found")

    purchase_receipt = None
    if update_invoice.purchase_receipt_id is not None:
        purchase_receipt = prRepository.get_purchase_receipt_by_id(db, update_invoice.purchase_receipt_id)
        if purchase_receipt is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")

    current_date = datetime.now(timezone.utc).date()

    if update_invoice.invoice_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Invoice Data can not be in the past")

    if update_invoice.due_date.date() < update_invoice.invoice_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Due date can not be beofre the invoice date")
    
    currency = currRepository.get_currency_by_id(db, update_invoice.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    if update_invoice.tax_rate < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate can not be negative")

    payment_term = ptRepository.get_payment_term_by_id(update_invoice.payment_term_id)
    if payment_term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Term ID is not found")
    
    if not update_invoice.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice must have at least one line")
    
    subtotal_amount = Decimal("0.00")
    total_discount_amount = Decimal("0.00")
    total_tax_amount = Decimal("0.00")
    grand_total = Decimal("0.00")
    outstanding_amount = Decimal("0.00")

    if update_invoice.due_date is not None:
        due_date = update_invoice.due_date
    else:
        due_days = getattr(payment_term, "due_days", None)
        if due_days is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Payment Term does not define due_days and no due_date was provided")
        due_date = update_invoice.invoice_date + timedelta(days=int(due_days))

    prepared_lines: list[dict] | None = None

    if new_lines is not None:
        if not new_lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice must at least have one line")

        subtotal_amount = Decimal("0.00")
        total_discount_amount = Decimal("0.00")
        total_tax_amount = Decimal("0.00")
        prepared_lines = []

        for line in update_invoice.lines:
            if (
                line.item_id is None
                or line.uom_id is None
                or line.conversion_factor is None
                or line.quantity is None
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing fields are required")

            po_line = None
            if line.purchase_order_line_id is not None:
                po_line = poRepository.get_purchase_order_line_by_id(db, line.purchase_order_line_id)
                if po_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order Line ID is not found")
                if update_invoice.purchase_order_id is not None and po_line.purchase_order_id != update_invoice.purchase_order_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order Line does not belong to the selected Purchase Order")

            pr_line = None
            if line.purchase_receipt_line_id is not None:
                pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
                if pr_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt Line ID is not found")
                if update_invoice.purchase_receipt_id is not None and pr_line.purchase_receipt_id != update_invoice.purchase_receipt_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line does not belong to the selected Purchase Receipt")

            item = itemRepository.get_item_by_id(db, line.item_id)
            if item is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
            if not item.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

            uom = uomRepository.get_uom_by_id(db, line.uom_id)
            if uom is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
            if not uom.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

            if line.quantity < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity can not be negative")

            if line.conversion_factor <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor can not be zero or negative")

            if line.unit_price < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price can not be negative")

            if line.discount_amount is not None and line.discount_amount < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Discount Amount can not be negative")

            if line.discount_percentage is not None and (line.discount_percentage < Decimal("0") or line.discount_percentage > Decimal("100")):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Discount Percentage can not be negative or higher than 100%")

            if line.discount_percentage is not None and line.discount_amount is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Discount percentage and discount amount can not be entered once")

            gross_amount = Decimal(line.quantity) * Decimal(line.unit_price)
            dsc_amount = Decimal("0.00")
            dsc_percentage: Decimal | None = None

            if line.discount_percentage is not None:
                dsc_amount = gross_amount * (line.discount_percentage / Decimal("100"))
                dsc_percentage = line.discount_percentage
            elif line.discount_amount is not None:
                dsc_amount = line.discount_amount
                dsc_percentage = (dsc_amount / gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

            net_amount = gross_amount - dsc_amount
            tax_amount = net_amount * (update_invoice.tax_rate/Decimal("100"))
            line_total = net_amount + tax_amount
            
            subtotal_amount += gross_amount
            total_discount_amount += dsc_amount
            total_tax_amount += tax_amount

            prepared_lines.append(
                {
                    "purchase_order_line_id": po_line.id if po_line is not None else None,
                    "purchase_receipt_line_id": pr_line.id if pr_line is not None else None,
                    "item_id": line.item_id,
                    "description": line.description,
                    "quantity": line.quantity,
                    "uom_id": line.uom_id,
                    "conversion_factor": line.conversion_factor,
                    "unit_price": line.unit_price,
                    "discount_percentage": dsc_percentage,
                    "discount_amount": dsc_amount,
                    "tax_amount": tax_amount,
                    "line_total": line_total
                }
            )

        invoice.subtotal_amount = subtotal_amount
        invoice.total_tax_amount = total_tax_amount
        invoice.total_discount_amount = total_discount_amount
        invoice.grand_total = grand_total
        invoice.outstanding_amount = outstanding_amount
        invoice.due_date = due_date

    return repository.update_purchase_invoice(db, invoice, prepared_lines) 