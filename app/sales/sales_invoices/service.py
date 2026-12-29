from fastapi import HTTPException, status
from app.sales.sales_invoices.enums import Status
from app.sales.sales_invoices.schemas import HeaderCreate, HeaderUpdate
from sqlalchemy.orm import Session
from app.systemadministration.customers import repository as customerRepository
from app.sales.sales_order import repository as soRepository
from app.sales.delivery_note import repository as dnRepository
from app.systemadministration.currencies import repository as currencyRepository
from app.sales.sales_payment_terms import repository as sptRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as uomRepository
from app.sales.sales_invoices import repository
from app.sales.sales_order.enums import Status as soStatus
from app.sales.delivery_note.enums import Status as dnStatus
from datetime import datetime, timezone, timedelta
from app.sales.sales_invoices.models import SalesInvoice
from decimal import Decimal
from app.sales.price_lists import repository as plRepository


def overdue_status(invoice: SalesInvoice ) -> bool:
    if invoice.status not in (Status.SUBMITTED.value, Status.PARTIALLY_PAID.value) or invoice.due_date is None:
        return False
    due_date = invoice.due_date.date() if isinstance(invoice.due_date, datetime) else invoice.due_date
    current_date = datetime.now(timezone.utc).date()

    if due_date < current_date and invoice.status != Status.OVERDUE.value:
        invoice.status = Status.OVERDUE.value
        return True
    return False
    
def get_sales_invoices(db: Session):
    invoices = repository.get_sales_invoices(db)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Sales Invoices were found")
    overdued_invoices = [inv for inv in invoices if overdue_status(inv)]
    if overdued_invoices:
        db.commit()
        for inv in overdued_invoices:
            db.refresh(inv)
    
    return invoices

def get_sales_invoice_by_id(db: Session, invoice_id: int):
    invoice = repository.get_sales_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Invoice ID is not found")
    if overdue_status(invoice):
        db.commit()
        db.refresh(invoice)
    
    return invoice

def get_sales_invoices_by_customer_id(db: Session, customer_id: int):
    invoices = repository.get_sales_invoices_by_customer_id(db, customer_id)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID does not have a Sales Invoice")
    overdued_invoices = [inv for inv in invoices if overdue_status(inv)]
    if overdued_invoices:
        db.commit()
        for inv in overdued_invoices:
            db.refresh(inv)
    
    return invoices

def get_sales_invoices_by_sales_order_id(db: Session, order_id: int):
    invoices = repository.get_sales_invoices_by_sales_order_id(db, order_id)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not linked with a Sales Invoice")
    overdued_invoices = [inv for inv in invoices if overdue_status(inv)]
    if overdued_invoices:
        db.commit()
        for inv in overdued_invoices:
            db.refresh(inv)
    
    return invoices

def get_sales_invoices_by_delivery_note_id(db: Session, note_id: int):
    invoices = repository.get_sales_invoices_by_delivery_note_id(db, note_id)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not linked with a Sales Invoice")
    overdued_invoices = [inv for inv in invoices if overdue_status(inv)]
    if overdued_invoices:
        db.commit()
        for inv in overdued_invoices:
            db.refresh(inv)
    
    return invoices

def get_sales_invoices_by_item_id(db: Session, item_id: int):
    invoices = repository.get_sales_invoices_by_item_id(db, item_id)
    if not invoices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID does not have a Sales Invoice")
    overdued_invoices = [inv for inv in invoices if overdue_status(inv)]
    if overdued_invoices:
        db.commit()
        for inv in overdued_invoices:
            db.refresh(inv)
    
    return invoices

def create_sales_invoice(db: Session, new_invoice: HeaderCreate):
    existing_invoice = repository.get_sales_invoice_by_document_number(db, new_invoice.document_number)
    if existing_invoice is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice already exists")

    customer = customerRepository.get_customer_profile_by_id(db, new_invoice.customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if new_invoice.price_list_id is not None:
        price_list = plRepository.get_price_list_by_id(db, new_invoice.price_list_id)
        if price_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
        if not price_list.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List is inactive")

    if new_invoice.sales_order_id is not None:
        sales_order = soRepository.get_sales_order_by_id(db, new_invoice.sales_order_id)
        if sales_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")
        if sales_order.status not in (soStatus.SUBMITTED.value, soStatus.PARTIAL.value, soStatus.FULFILLED.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must be submitted, partially delivered, or fully delivered")

    delivery_note = None
    if new_invoice.delivery_note_id is not None:
        delivery_note = dnRepository.get_delivery_note_by_id(db, new_invoice.delivery_note_id)
        if delivery_note is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")
        if delivery_note.status not in (dnStatus.TO_BILL.value, dnStatus.PARTIALLY_BILLED.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note must be to bill or partially billed")
        if new_invoice.sales_order_id is not None and delivery_note.sales_order_id != new_invoice.sales_order_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order ID linked in Delivery Note is not the same as the applied Sales Order ID")

    currency = None
    if new_invoice.currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, new_invoice.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    sales_payment_terms = None
    due_date = new_invoice.invoice_date
    if new_invoice.payment_terms_id is not None:
        sales_payment_terms = sptRepository.get_payment_term_by_id(db, new_invoice.payment_terms_id)
        if sales_payment_terms is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Terms ID is not found")
        if not sales_payment_terms.is_active: 
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Terms is inactive")
        due_date = new_invoice.invoice_date + timedelta(days=int(sales_payment_terms.due_days or 0))

    header_tax_rate = new_invoice.tax_rate if new_invoice.tax_rate is not None else Decimal("0")
    if header_tax_rate < Decimal("0") or header_tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate must be between 0 and 100")
    
    if not new_invoice.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice must at least have one line")
    
    subtotal_amount = Decimal("0")
    total_discount_amount = Decimal("0")
    total_tax_amount = Decimal("0")
    prepared_lines: list[dict] = []

    for line in new_invoice.lines:

        if new_invoice.sales_order_id is not None and line.sales_order_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order ID cannot be implemented when Sales Order Line ID is missing")
        if new_invoice.delivery_note_id is not None and line.delivery_note_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note ID cannot be implemented when Delivery Note Line ID is missing")

        so_line = None
        if line.sales_order_line_id is not None:
            so_line = soRepository.get_sales_order_line_by_id(db, line.sales_order_line_id)
            if so_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order Line ID is not found")
            if line.delivery_note_line_id is None:
                if so_line.item_id != line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from Sales Order item ID")
                if so_line.quantity < line.quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than Sales Order quantity")
                if so_line.uom_id != line.uom_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from the Sales Order UOM ID")
                if so_line.conversion_factor != line.conversion_factor:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor differs from the Sales Order conversion factor")
                if line.unit_price is not None and so_line.unit_price != line.unit_price:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price differs from the Sales Order unit price")

        if line.delivery_note_line_id is not None:
            dn_line = dnRepository.get_delivery_note_line_by_id(db, line.delivery_note_line_id)
            if dn_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note Line ID is not found")
            if dn_line.item_id != line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from Delivery Note item ID")
            if dn_line.quantity < line.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than the Delivery Note quantity")
            if dn_line.uom_id != line.uom_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from the Delivery Note UOM ID")
            if dn_line.conversion_factor != line.conversion_factor:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor differs from the Delivery Note conversion factor")
            if so_line is not None and line.unit_price is not None and so_line.unit_price != line.unit_price:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price differs from the Sales Order unit price")

        if line.unit_price is None:
            if so_line is not None:
                unit_price = so_line.unit_price
            elif new_invoice.price_list_id is None:
                unit_price = None
            else:
                item_price = plRepository.resolve_item_price(db, item_id=line.item_id, price_list_id=new_invoice.price_list_id, uom_id=line.uom_id, quantity=line.quantity, as_of=datetime.now(timezone.utc))
                if item_price is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item Price is not found")
                if not item_price.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item Price ID is inactive")
                if item_price.min_quantity > line.quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is less than the minimum quantity to sell")
                unit_price = item_price.price
        else:
            unit_price = line.unit_price

        tax_rate = line.tax_rate if line.tax_rate is not None else new_invoice.tax_rate
        line_tax_rate = tax_rate if tax_rate is not None else Decimal("0")
        if line_tax_rate < Decimal("0") or line_tax_rate > Decimal("100"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate must be between 0 and 100")


        if unit_price is None:
            gross_amount = Decimal("0")
            dsc_amount = Decimal("0")
            dsc_percentage = Decimal("0")
            tax_amount = Decimal("0")
            line_total = Decimal("0")
        else:

            if line.discount_percentage is not None and line.discount_amount is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot implement both discount percentage and discount amount at the same time")

            gross_amount = line.quantity * unit_price
            dsc_amount = Decimal("0")
            dsc_percentage = Decimal("0")
            
            if line.discount_percentage is not None:
                dsc_percentage = line.discount_percentage
                if dsc_percentage < Decimal("0") or dsc_percentage > Decimal("100"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")
                dsc_amount = gross_amount * (dsc_percentage / Decimal("100"))
            elif line.discount_amount is not None:
                dsc_amount = line.discount_amount
                if dsc_amount < Decimal("0") or dsc_amount > gross_amount:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount cannot be negative")
                dsc_percentage = (dsc_amount / gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")
        
            net_amount = gross_amount - dsc_amount
            tax_amount = net_amount * (tax_rate/Decimal("100"))
            line_total = net_amount + tax_amount

        subtotal_amount += gross_amount
        total_discount_amount += dsc_amount
        total_tax_amount += tax_amount

        prepared_lines.append(
            {
                "sales_order_line_id": line.sales_order_line_id,
                "delivery_note_line_id": line.delivery_note_line_id,
                "item_id": line.item_id,
                "description": line.description,
                "quantity": line.quantity,
                "uom_id": line.uom_id,
                "conversion_factor": line.conversion_factor,
                "unit_price": unit_price,
                "discount_amount": dsc_amount,
                "discount_percentage": dsc_percentage,
                "tax_rate": line_tax_rate,
                "tax_amount": tax_amount,
                "line_total": line_total
            }
        )

    grand_total = subtotal_amount - total_discount_amount + total_tax_amount
    paid_amount = Decimal(getattr(new_invoice, "paid_amount", None) or 0)
    if paid_amount < Decimal("0") or paid_amount > grand_total:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Paid Amount cannot be negative or greater than the grand total")
    outstanding_amount = grand_total - paid_amount
    new_data = {
        "document_number": new_invoice.document_number,
        "customer_id": new_invoice.customer_id,
        "sales_order_id": new_invoice.sales_order_id,
        "delivery_note_id": new_invoice.delivery_note_id,
        "invoice_date": new_invoice.invoice_date,
        "due_date": due_date,
        "currency_id": new_invoice.currency_id,
        "price_list_id": new_invoice.price_list_id,
        "payment_terms_id": new_invoice.payment_terms_id,
        "billing_address": new_invoice.billing_address,
        "status": Status.DRAFT.value,
        "tax_rate": header_tax_rate,
        "subtotal_amount": subtotal_amount,
        "total_discount_amount": total_discount_amount,
        "total_tax_amount": total_tax_amount,
        "grand_total": grand_total,
        "paid_amount": paid_amount,
        "outstanding_amount": outstanding_amount,
        "remarks": new_invoice.remarks
    }
    return repository.create_sales_invoice(db, new_data, prepared_lines)

def submit_sales_invoice(db: Session, invoice_id: int):
    invoice = repository.get_sales_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")

    if invoice.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft sales invoices can be documented")

    if invoice.price_list_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is required")
    if invoice.payment_terms_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Terms ID is required")
    if invoice.currency_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is required")
    if invoice.billing_address is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Billing Address is required")
    
    for line in invoice.lines:
        if line.unit_price is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price is required to submit")

    if invoice.grand_total == invoice.paid_amount:
        invoice.status = Status.PAID.value
    elif invoice.grand_total > invoice.paid_amount and invoice.paid_amount > 0:
        invoice.status = Status.PARTIALLY_PAID.value
    elif invoice.grand_total > invoice.paid_amount == 0:
        invoice.status = Status.UNPAID.value

    db.commit()
    db.refresh(invoice)
    return invoice

def cancel_sales_invoice(db: Session, invoice_id: int):
    invoice = repository.get_sales_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")

    if invoice.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice is already cancelled")

    invoice.status = Status.CANCELLED.value

    db.commit()
    db.refresh(invoice)
    return invoice

def update_sales_invoice(db: Session, invoice_id: int, update_invoice = HeaderUpdate):
    invoice = repository.get_sales_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")

    if invoice.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft sales invoices can be edited")

    update_data = update_invoice.model_dump(exclude_unset=True)
    has_lines = update_data.pop("lines", None)

    for key, value in update_data.items():
        setattr(invoice, key, value)

    if invoice.customer_id is not None:
        customer = customerRepository.get_customer_profile_by_id(db, invoice.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if invoice.price_list_id is not None:
        price_list = plRepository.get_price_list_by_id(db, invoice.price_list_id)
        if price_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
        if not price_list.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    if invoice.sales_order_id is not None:
        sales_order = soRepository.get_sales_order_by_id(db, invoice.sales_order_id)
        if sales_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")
        if sales_order.status not in (soStatus.SUBMITTED.value, soStatus.PARTIAL.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must be submitted or partial")

    if invoice.delivery_note_id is not None:
        delivery_note = dnRepository.get_delivery_note_by_id(db, invoice.delivery_note_id)
        if delivery_note is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")
        if delivery_note.status not in (dnStatus.TO_BILL.value, dnStatus.PARTIALLY_BILLED.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery note status must be to bill or partially billed")
        if invoice.sales_order_id is not None and delivery_note.sales_order_id != invoice.sales_order_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order ID linked in Delivery Note is not the same as the applied Sales Order ID")

    if invoice.currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, invoice.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    sales_payment_terms = None
    if invoice.payment_terms_id is not None:
        sales_payment_terms = sptRepository.get_payment_term_by_id(db, invoice.payment_terms_id)
        if sales_payment_terms is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Terms ID is not found")
        if not sales_payment_terms.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Term ID is inactive")
    
    if sales_payment_terms is not None and invoice.invoice_date is not None:
        invoice.due_date = invoice.invoice_date + timedelta(days=int(sales_payment_terms.due_days or 0))

    header_tax_rate = invoice.tax_rate if invoice.tax_rate is not None else Decimal("0")
    if header_tax_rate < Decimal("0") or header_tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate must be between 0 and 100")
    invoice.tax_rate = header_tax_rate

    prepared_lines: list[dict] | None = None
    if has_lines is not None:
        if not has_lines and not update_invoice.lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID must have at least one line")

        subtotal_amount = Decimal("0")
        total_discount_amount = Decimal("0")
        total_tax_amount = Decimal("0")
        prepared_lines = []

        for line in update_invoice.lines:

            if invoice.sales_order_id is not None and line.sales_order_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order ID cannot be implemented when Sales Order Line ID is missing")
            if invoice.delivery_note_id is not None and line.delivery_note_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note ID cannot be implemented when Delivery Note Line ID is missing")

            so_line = None
            if line.sales_order_line_id is not None:
                so_line = soRepository.get_sales_order_line_by_id(db, line.sales_order_line_id)
                if so_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order Line ID is not found")
                if line.delivery_note_line_id is None:
                    if so_line.item_id != line.item_id:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from the Sales Order item ID")
                    if so_line.quantity < line.quantity:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than the Sales Order quantity")
                    if so_line.uom_id != line.uom_id:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from the Sales Order UOM ID")
                    if so_line.conversion_factor != line.conversion_factor:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor differs from the Sales Order conversion factor")
                    if line.unit_price is not None and so_line.unit_price != line.unit_price:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price differs from the Sales Order unit price")

            if line.delivery_note_line_id is not None:
                dn_line = dnRepository.get_delivery_note_line_by_id(db, line.delivery_note_line_id)
                if dn_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note Line ID is not found")
                if dn_line.item_id != line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from the Delivery Note item ID")
                if dn_line.quantity < line.quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than the Delivery Note quantity")
                if dn_line.uom_id != line.uom_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from the Delivery Note UOM ID")
                if dn_line.conversion_factor != line.conversion_factor:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor differs from the Delivery Note conversion factor")
                if so_line is not None and line.unit_price is not None and so_line.unit_price != line.unit_price:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price differs from the Sales Order unit price")
                
            if line.unit_price is None:
                if so_line is not None:
                    unit_price = so_line.unit_price
                elif invoice.price_list_id is None:
                    unit_price = None
                else:
                    item_price = plRepository.resolve_item_price(db, item_id=line.item_id, price_list_id=invoice.price_list_id, uom_id=line.uom_id, quantity=line.quantity, as_of=datetime.now(timezone.utc))
                    if item_price is None:
                        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item Price is not found")
                    if not item_price.is_active:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item Price ID is inactive")
                    if item_price.min_quantity > line.quantity:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is less than the minimum quantity to sell")
                    unit_price = item_price.price
            else:
                unit_price = line.unit_price

            tax_rate = line.tax_rate if line.tax_rate is not None else Decimal("0")
            line_tax_rate = tax_rate if tax_rate is not None else Decimal("0")

            if line_tax_rate < Decimal("0") or line_tax_rate > Decimal("100"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate must be between 0 and 100")

            if unit_price is None:
                gross_amount = Decimal("0")
                dsc_amount = Decimal("0")
                dsc_percentage = Decimal("0")
                tax_amount = Decimal("0")
                line_total = Decimal("0")

            else:
                if line.discount_percentage is not None and line.discount_amount is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot implement both discount percentage and discount amount at the same time")

                gross_amount = line.quantity * unit_price
                dsc_amount = Decimal("0")
                dsc_percentage = Decimal("0")

                if line.discount_percentage is not None:
                    dsc_percentage = line.discount_percentage
                    if dsc_percentage < Decimal("0") or dsc_percentage > Decimal("100"):
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")
                    dsc_amount = gross_amount * (dsc_percentage / Decimal("100"))
                elif line.discount_amount is not None:
                    dsc_amount = line.discount_amount
                    if dsc_amount < Decimal("0") or dsc_amount > gross_amount:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount cannot be negative")
                    dsc_percentage = (dsc_amount / gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

                net_amount = gross_amount - dsc_amount
                tax_amount = net_amount * (tax_rate/Decimal("100"))
                line_total = net_amount + tax_amount

            subtotal_amount += gross_amount
            total_discount_amount += dsc_amount
            total_tax_amount += tax_amount

            prepared_lines.append(
                {
                    "sales_order_line_id": line.sales_order_line_id,
                    "delivery_note_line_id": line.delivery_note_line_id,
                    "item_id": line.item_id,
                    "description": line.description,
                    "quantity": line.quantity,
                    "uom_id": line.uom_id,
                    "conversion_factor": line.conversion_factor,
                    "unit_price": unit_price,
                    "discount_amount": dsc_amount,
                    "discount_percentage": dsc_percentage,
                    "tax_rate": line_tax_rate,
                    "tax_amount": tax_amount,
                    "line_total": line_total
                }
            )

        grand_total = subtotal_amount - total_discount_amount + total_tax_amount
        invoice.subtotal_amount = subtotal_amount
        invoice.total_discount_amount = total_discount_amount
        invoice.total_tax_amount = total_tax_amount
        invoice.grand_total = grand_total
    else:
        grand_total = invoice.grand_total or 0

    paid_amount = invoice.paid_amount or 0
    if paid_amount < Decimal("0") or paid_amount > grand_total:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Paid amount cannot be negative or greater than grand total")

    invoice.paid_amount = paid_amount
    invoice.outstanding_amount = grand_total - paid_amount

    return repository.update_sales_invoice(db, invoice, prepared_lines)