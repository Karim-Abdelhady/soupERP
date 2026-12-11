from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.purchasing.purchase_return.models import PurchaseReturn, PurchaseReturnLine

def get_purchase_returns(db: Session):
    statement = (
        select(PurchaseReturn)
        .options(selectinload(PurchaseReturn.lines))
    )
    return db.scalars(statement).all()

def get_purchase_return_by_id(db: Session, return_id: int):
    statement = (
        select(PurchaseReturn)
        .options(selectinload(PurchaseReturn.lines))
        .where(PurchaseReturn.id == return_id)
    )
    return db.scalar(statement)

def get_purchase_return_by_document_number(db: Session, document_number: str):
    statement = (
        select(PurchaseReturn)
        .options(selectinload(PurchaseReturn.lines))
        .where(PurchaseReturn.document_number == document_number)
    )
    return db.scalar(statement)

def get_purchase_returns_by_item_id(db: Session, item_id: int):
    statement = (
        select(PurchaseReturn)
        .options(selectinload(PurchaseReturn.lines))
        .where(PurchaseReturnLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_purchase_returns_by_warehouse_id(db: Session, warehouse_id: int):
    statement = (
        select(PurchaseReturn)
        .options(selectinload(PurchaseReturn.lines))
        .where(PurchaseReturnLine.warehouse_id == warehouse_id)
    )
    return db.scalars(statement).all()

def get_purchase_returns_by_receipt_id(db: Session, receipt_id: int):
    statement = (
        select(PurchaseReturn)
        .options(selectinload(PurchaseReturn.lines))
        .where(PurchaseReturn.purchase_receipt_id == receipt_id)
    )
    return db.scalars(statement).all()

def get_purchase_returns_by_invoice_id(db: Session, invoice_id: int):
    statement = (
        select(PurchaseReturn)
        .options(selectinload(PurchaseReturn.lines))
        .where(PurchaseReturn.purchase_invoice_id == invoice_id)
    )
    return db.scalars(statement).all()

def create_purchase_return(db: Session, new_return: PurchaseReturn, lines_data: list[dict]):
    new_data = PurchaseReturn(**new_return)
    for line in lines_data:
        new_data.lines.append(PurchaseReturnLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_purchase_return(db: Session, update_return: PurchaseReturn, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_return.lines.clear()
        db.flush()
        for line in lines_data:
            update_return.lines.append(PurchaseReturnLine(**line))
        db.commit()
        db.refresh(update_return)
        return update_return