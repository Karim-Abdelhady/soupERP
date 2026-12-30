from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, desc
from app.sales.returns.sales_return.models import SalesReturn, SalesReturnLine
from app.sales.sales_invoices.models import SalesInvoice, SalesInvoiceLine
from app.sales.sales_invoices.enums import Status as siStatus

def get_sales_returns(db: Session):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
    )
    return db.scalars(statement).all()

def get_sales_return_by_id(db: Session, return_id: int):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
        .where(SalesReturn.id == return_id)
    )
    return db.scalar(statement)

def get_sales_invoice_by_delivery_note_id(db: Session, note_id: int):
    statement = (
        db.query(SalesInvoice)
        .filter(
            SalesInvoice.delivery_note_id == note_id,
            SalesInvoice.status != siStatus.CANCELLED.value
        )
        .order_by(desc(SalesInvoice.id))
        .first()
    )
    return statement

def get_sales_invoice_line_by_delivery_note_line_id(db: Session, line_id: int):
    statement = (
        db.query(SalesInvoiceLine)
        .join(SalesInvoice)
        .filter(
            SalesInvoiceLine.delivery_note_line_id == line_id,
            SalesInvoice.status != siStatus.CANCELLED.value
        )
        .order_by(desc(SalesInvoiceLine.id))
        .first()
    )
    return statement

def get_sales_invoice_line_by_sales_return_line(db: Session, return_line_id: int) -> SalesInvoiceLine | None:
    statement = (
        select(SalesReturnLine)
        .join(
            SalesReturnLine,
            SalesReturnLine.sales_invoice_line_id == SalesInvoiceLine.id
        )
        .where(
            SalesInvoiceLine.sales_invoice_id == return_line_id
        )
    )
    return db.scalar(statement)

def get_sales_return_by_document_number(db: Session, document_number: str):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
        .where(SalesReturn.document_number == document_number)
    )
    return db.scalar(statement)

def get_sales_return_line_by_id(db: Session, line_id: int):
    statement = (
        select(SalesReturnLine)
        .where(SalesReturnLine.id == line_id)
    )
    return db.scalar(statement)

def get_sales_returns_by_delivery_note_id(db: Session, note_id: int):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
        .where(SalesReturn.delivery_note_id == note_id)
    )
    return db.scalars(statement).all()

def get_sales_returns_by_sales_invoice_id(db: Session, invoice_id: int):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
        .where(SalesReturn.sales_invoice_id == invoice_id)
    )
    return db.scalars(statement).all()

def get_sales_returns_by_warehouse_id(db: Session, warehouse_id: int):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
        .where(SalesReturn.warehouse_id == warehouse_id)
    )
    return db.scalars(statement).all()

def get_sales_returns_by_item_id(db: Session, item_id: int):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
        .where(SalesReturnLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_sales_returns_by_batch_id(db: Session, batch_id: int):
    statement = (
        select(SalesReturn)
        .options(selectinload(SalesReturn.lines))
        .where(SalesReturnLine.batch_id == batch_id)
    )
    return db.scalars(statement).all()

def create_sales_return(db: Session, new_return: SalesReturn, lines_data: list[dict]):
    new_data = SalesReturn(**new_return)
    for line in lines_data:
        new_data.lines.append(SalesReturnLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_sales_return(db: Session, update_return: SalesReturn, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_return.lines.clear()
        db.flush()
        for line in lines_data:
            update_return.lines.append(SalesReturnLine(**line))
        db.commit()
        db.refresh(update_return)
        return update_return