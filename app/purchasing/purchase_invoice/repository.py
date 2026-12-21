from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.purchasing.purchase_invoice.models import PurchaseInvoice, PurchaseInvoiceLine

def get_purchase_invoices(db: Session):
    statement = (
        select(PurchaseInvoice)
        .options(selectinload(PurchaseInvoice.lines))
    )
    return db.scalars(statement).all()

def get_purchase_invoice_by_id(db: Session, invoice_id: int):
    statement = (
        select(PurchaseInvoice)
        .options(selectinload(PurchaseInvoice.lines))
        .where(PurchaseInvoice.id == invoice_id)
    )
    return db.scalar(statement)

def get_purchase_invoice_line_by_id(db: Session, line_id: int) -> PurchaseInvoiceLine | None:
    statement = (
        db.query(PurchaseInvoiceLine)
        .filter(PurchaseInvoiceLine.id == line_id)
        .first()
    )
    return statement

def get_purchase_invoice_by_documet_number(db: Session, document_number: str):
    statement = (
        select(PurchaseInvoice)
        .options(selectinload(PurchaseInvoice.lines))
        .where(PurchaseInvoice.document_number == document_number)
    )
    return db.scalar(statement)

def get_purchase_invoices_by_item_id(db: Session, item_id: int):
    statement = (
        select(PurchaseInvoice)
        .options(selectinload(PurchaseInvoice.lines))
        .where(PurchaseInvoiceLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_purchase_invoices_by_purchase_receipt_id(db: Session, receipt_id: int):
    statement = (
        select(PurchaseInvoice)
        .options(selectinload(PurchaseInvoice.lines))
        .where(PurchaseInvoice.purchase_receipt_id == receipt_id)
    )
    return db.scalars(statement).all()

def get_purchase_invoices_by_purchase_order_id(db: Session, order_id: int):
    statement = (
        select(PurchaseInvoice)
        .options(selectinload(PurchaseInvoice.lines))
        .where(PurchaseInvoice.purchase_order_id == order_id)
    )
    return db.scalars(statement).all()

def create_purchase_invoice(db: Session, new_order: PurchaseInvoice, lines_data: list[dict]):
    new_data = PurchaseInvoice(**new_order)
    for line in lines_data:
        new_data.lines.append(PurchaseInvoiceLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_purchase_invoice(db: Session, update_order: PurchaseInvoice, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_order.lines.clear()
        db.flush()
        for line in lines_data:
            update_order.lines.append(PurchaseInvoiceLine(**line))
        db.commit()
        db.refresh(update_order)
        return update_order