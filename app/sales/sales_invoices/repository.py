from app.sales.sales_invoices.models import SalesInvoice, SalesInvoiceLine
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

def get_sales_invoices(db: Session):
    statement = (
        select(SalesInvoice)
        .options(selectinload(SalesInvoice.lines))
    )
    return db.scalars(statement).all()

def get_sales_invoice_by_id(db: Session, invoice_id: int):
    statement = (
        select(SalesInvoice)
        .options(selectinload(SalesInvoice.lines))
        .where(SalesInvoice.id == invoice_id)
    )
    return db.scalar(statement)

def get_sales_invoice_line_by_id(db: Session, line_id: int):
    statement = (
        select(SalesInvoiceLine)
        .where(SalesInvoiceLine.id == line_id)
    )
    return db.scalar(statement)

def get_sales_invoice_by_document_number(db: Session, document_number: str):
    statement = (
        select(SalesInvoice)
        .options(selectinload(SalesInvoice.lines))
        .where(SalesInvoice.document_number == document_number)
    )
    return db.scalar(statement)

def get_sales_invoices_by_customer_id(db: Session, customer_id: int):
    statement = (
        select(SalesInvoice)
        .options(selectinload(SalesInvoice.lines))
        .where(SalesInvoice.customer_id == customer_id)
    )
    return db.scalars(statement).all()

def get_sales_invoices_by_sales_order_id(db: Session, order_id: int):
    statement = (
        select(SalesInvoice)
        .options(selectinload(SalesInvoice.lines))
        .where(SalesInvoice.sales_order_id == order_id)
    )

    return db.scalars(statement).all()

def get_sales_invoices_by_delivery_note_id(db: Session, note_id: int):
    statement = (
        select(SalesInvoice)
        .options(selectinload(SalesInvoice.lines))
        .where(SalesInvoice.delivery_note_id == note_id)
    )
    return db.scalars(statement).all()

def get_sales_invoices_by_item_id(db: Session, item_id: int):
    statement = (
        select(SalesInvoice)
        .options(selectinload(SalesInvoice.lines))
        .where(SalesInvoiceLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def create_sales_invoice(db: Session, new_invoice: SalesInvoice, lines_data: list[dict]):
    new_data = SalesInvoice(**new_invoice)
    for line in lines_data:
        new_data.lines.append(SalesInvoiceLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_sales_invoice(db: Session, update_invoice: SalesInvoice, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_invoice.lines.clear()
        db.flush()
        for line in lines_data:
            update_invoice.lines.append(SalesInvoiceLine(**line))
        db.commit()
        db.refresh(update_invoice)
        return update_invoice