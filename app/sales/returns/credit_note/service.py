from app.sales.returns.credit_note import repository
from app.sales.sales_invoices import repository as siRepository
from app.sales.returns.sales_return import repository as srRepository
from app.systemadministration.currencies import repository as currencyRepository
from app.inventory.items import repository as itemRepository
from app.sales.returns.credit_note.enums import Status
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.sales.returns.credit_note.schemas import HeaderCreate, HeaderUpdate
from app.sales.sales_invoices.enums import Status as siStatus
from app.sales.returns.sales_return.enums import ReturnStatus
from decimal import Decimal

def get_credit_notes(db: Session):
    notes = repository.get_credit_notes(db)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Credit Notes were found")
    return notes

def get_credit_note_by_id(db: Session, note_id: int):
    note = repository.get_credit_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Credit Note ID is not found")
    return note

def get_credit_notes_by_sales_invoice_id(db: Session, invoice_id: int):
    notes = repository.get_credit_notes_by_sales_invoice_id(db, invoice_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not linked with a Credit Note")
    return notes

def get_credit_notes_by_sales_return_id(db: Session, return_id: int):
    notes = repository.get_credit_notes_by_sales_return_id(db, return_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, dedtail = "Sales Return ID is not linked with a Credit Note")
    return notes

def get_credit_notes_by_item_id(db: Session, item_id: int):
    notes = repository.get_credit_notes_by_item_id(db, item_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not linked with a Credit Note")
    return notes

def create_credit_note(db: Session, new_note: HeaderCreate):
    existing_credit_note = repository.get_credit_note_by_document_number(db, new_note.document_number)
    if existing_credit_note is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Credit Note already exists")

    if new_note.sales_invoice_id is None and new_note.sales_return_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "At least Sales Invoice ID or a Sales Return with linked Sales Invoice must be implemented")
   
    sales_return = None
    if new_note.sales_return_id is not None:
        sales_return = srRepository.get_sales_return_by_id(db, new_note.sales_return_id)
        if sales_return is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Return ID is not found")
        if sales_return.status != ReturnStatus.SUBMITTED.value:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return must be submitted")

    header_sales_invoice = new_note.sales_invoice_id
    if header_sales_invoice is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID is required and Sales Return ID does not have a linked Sales Invoice ID")
    elif sales_return is not None and sales_return.sales_invoice_id not in (None, header_sales_invoice):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID applied in Sales Return differs from the one in Credit Note")

    sales_invoice = siRepository.get_sales_invoice_by_id(db, header_sales_invoice)
    if sales_invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")
    if sales_invoice.status not in (siStatus.PAID.value, siStatus.PARTIALLY_PAID.value):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice must be paid or partially paid")
    
    currency = sales_invoice.currency_id
    if currency is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice does not have a currency ID")
    if new_note.currency_id is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is only implemented from linked Sales Invoice")

    if not new_note.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Credit Note must have at least one line")

    subtotal_amount = Decimal("0")
    total_discount_amount = Decimal("0")
    total_tax_amount = Decimal("0")
    prepared_lines: list[dict] = []

    for line in new_note.lines:
        if new_note.sales_invoice_id is not None and line.sales_invoice_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID cannot be implemented when Sales Invoice Line ID is missing")

        si_line = siRepository.get_sales_invoice_line_by_id(db, line.sales_invoice_line_id)
        if si_line is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice Line ID is not found")
        if si_line is not None and si_line.sales_invoice_id != new_note.sales_invoice_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header is not linked with the Sales Invoice ID")
        if new_note.sales_invoice_id is None and line.sales_invoice_line_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID cannot be implemented when Sales Invoice ID is missing")
        
        item_id = si_line.item_id
        if item_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have a Item ID")
        if line.item_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID can be only implemented from linked Sales Invoice")
        
        quantity = si_line.quantity
        if quantity is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have quantity")
        if line.quantity is not None:
            if si_line.quantity < line.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than the Sales Invoice quantity")
            quantity = line.quantity

        unit_price = si_line.unit_price
        if unit_price is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have unit price")
        if line.unit_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price can be only implemented from linked Sales Invoice")
        
        discount_amount = si_line.discount_amount
        if line.discount_amount is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount Amount can be only obtained from linked Sales Invoice")
        
        tax_rate = si_line.tax_rate
        if tax_rate is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have tax rate")
        if line.tax_rate is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate can be only implemented from linked Sales Invoice")

        line_discount = discount_amount if discount_amount is not None else Decimal("0")
        gross_amount = quantity * unit_price
        net_amount = gross_amount - discount_amount
        tax_amount = net_amount * (tax_rate / Decimal("100"))
        line_total = net_amount + tax_amount

        subtotal_amount += gross_amount
        total_discount_amount += discount_amount
        total_tax_amount += tax_amount

        prepared_lines.append(
            {
                "sales_invoice_line_id": line.sales_invoice_line_id,
                "item_id": item_id,
                "quantity": quantity,
                "unit_price": unit_price,
                "discount_amount": line_discount,
                "tax_rate": tax_rate,
                "tax_amount": tax_amount,
                "line_total": line_total
            }
        )

    grand_total = subtotal_amount - total_discount_amount + total_tax_amount
    new_data = {
        "document_number": new_note.document_number,
        "sales_invoice_id": header_sales_invoice,
        "sales_return_id": new_note.sales_return_id,
        "credit_date": new_note.credit_date,
        "reason": new_note.reason,
        "currency_id": currency,
        "subtotal_amount": subtotal_amount,
        "total_discount_amount": total_discount_amount,
        "total_tax_amount": total_tax_amount,
        "grand_total": grand_total,
        "status": Status.DRAFT.value
    }

    return repository.create_credit_note(db, new_data, prepared_lines)

def submit_credit_note(db: Session, note_id: int):
    note = repository.get_credit_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Credit Note ID is not found")

    if note.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft credit notes can be submitted")

    if note.status == Status.SUBMIT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Credit Note is already submitted")

    note.status = Status.SUBMIT.value

    db.commit()
    db.refresh(note)
    return note

def cancel_credit_note(db: Session, note_id: int):
    note = repository.get_credit_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Credit Note ID is not found")

    if note.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Credit Note ID is already cancelled")

    note.status = Status.CANCELLED.value

    db.commit()
    db.refresh(note)
    return note

def update_credit_note(db: Session, note_id: int, update_note: HeaderUpdate):
    note = repository.get_credit_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Credit Note ID is not found")

    if note.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft credit notes can be edited")

    update_data = update_note.model_dump(exclude_unset=True)
    has_lines = "lines" in update_data
    update_data.pop("lines", None)
    requested_currency_id = update_data.pop("currency_id", None)

    for key, value in update_data.items():
        setattr(note, key, value)

    if note.sales_invoice_id is None and note.sales_return_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "At least Sales Invoice ID or a Sales Return ID with linked Sales Invoice must be implemented")
    
    sales_return = None
    if note.sales_return_id is not None:
        sales_return = srRepository.get_sales_return_by_id(db, note.sales_invoice_id)
        if sales_return is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Return ID is not found")
        if sales_return.status != ReturnStatus.SUBMITTED.value:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return must be submitted")

    header_sales_invoice = note.sales_invoice_id
    if header_sales_invoice is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID is required and Sales Return ID does not have a linked Sales Invoice ID")
    if sales_return is not None and sales_return.sales_invoice_id not in (None, header_sales_invoice):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID applied in Sales Return differs from the one in Credit Note")
    
    sales_invoice = siRepository.get_sales_invoice_by_id(db, note.sales_invoice_id)
    if sales_invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")
    if sales_invoice.status not in (siStatus.PAID.value, siStatus.PARTIALLY_PAID.value):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice must be paid or partially paid")

    currency = sales_invoice.currency_id
    if currency is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice does not have a currency ID")
    if requested_currency_id is not None and requested_currency_id != currency:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is only implemented from linked Sales Invoice")

    prepared_lines: list[dict] | None = None
    if has_lines:
        if not update_note.lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Credit Note must have at least one line")

        subtotal_amount = Decimal("0")
        total_discount_amount = Decimal("0")
        total_tax_amount = Decimal("0")
        prepared_lines = []

        for line in update_note.lines:
            if line.sales_invoice_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice cannot be implemented when Sales Invoice Line ID is missing")
            
            si_line = siRepository.get_sales_invoice_line_by_id(db, line.sales_invoice_line_id)
            if si_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice Line ID is not found")
            if si_line.sales_invoice_id != header_sales_invoice:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header is not linked with the Sales Invoice ID")

            if si_line.item_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have a Item ID")
            if line.item_id is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID can be only implemented from linked Sales Invoice")
            item_id = si_line.item_id

            if si_line.quantity is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have quantity")
            quantity = line.quantity if line.quantity is not None else si_line.quantity
            if si_line.quantity < line.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than thet Sales Invoice line quantity")

            if si_line.unit_price is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have unit price")
            if line.unit_price is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price can be only implemented from linked Sales Invoice")
            unit_price = si_line.unit_price

            if line.discount_amount is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount Amount can be only obtrained from linked Sales Invoice Line")
            line_discount = si_line.discount_amount or 0

            if si_line.tax_rate is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Sales Invoice Line ID does not have tax rate")
            if line.tax_rate is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate can be only implemented from linked Sales Invoice")
            tax_rate = si_line.tax_rate

            gross_amount = quantity * unit_price
            net_amount = gross_amount - line_discount
            tax_amount = net_amount * (tax_rate / Decimal("100"))
            line_total = net_amount + tax_amount

            subtotal_amount += gross_amount
            total_discount_amount += line_discount
            total_tax_amount += tax_amount

            prepared_lines.append(
                {
                    "sales_invoice_line_id": line.sales_invoice_line_id,
                    "item_id": item_id,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount_amount": line_discount,
                    "tax_rate": tax_rate,
                    "tax_amount": tax_amount,
                    "line_total": line_total
                }
            )

        note.subtotal_amount = subtotal_amount
        note.total_discount_amount = total_discount_amount
        note.total_tax_amount = total_tax_amount
        note.grand_total = subtotal_amount - total_discount_amount + total_tax_amount

    note.sales_invoice_id = header_sales_invoice
    note.currency_id = currency

    return repository.update_credit_note(db, note, prepared_lines)
        