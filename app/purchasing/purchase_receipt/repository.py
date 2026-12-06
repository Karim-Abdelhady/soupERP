from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.purchasing.purchase_receipt.models import PurchaseReceipt, PurchaseReceiptLine

def get_purchase_receipts(db: Session):
    statement = (
        select(PurchaseReceipt)
        .options(selectinload(PurchaseReceipt.lines))
        )
    return db.scalars(statement).all()

def get_purchase_receipt_by_id(db: Session, receipt_id: int):
    statement = (
        select(PurchaseReceipt)
        .options(selectinload(PurchaseReceipt.lines))
        .where(PurchaseReceipt.id == receipt_id)
    )
    return db.scalar(statement)

def get_purchase_receipt_line_by_id(db: Session, line_id: int) -> PurchaseReceiptLine | None:
    statement = (
        db.query(PurchaseReceiptLine)
        .filter(PurchaseReceiptLine.id == line_id)
        .first()
    )
    return statement

def get_purchase_receipts_by_item_id(db: Session, item_id: int):
    statement = (
        select(PurchaseReceipt)
        .options(selectinload(PurchaseReceipt.lines))
        .where(PurchaseReceipt.item_id == item_id)
    )
    return db.scalars(statement)

def get_purchase_receipts_by_warehouse_id(db: Session, warehouse_id: int):
    statement = (
        select(PurchaseReceipt)
        .options(selectinload(PurchaseReceipt.lines))
        .where(PurchaseReceiptLine.warehouse_id == warehouse_id)
    )
    return db.scalars(statement)

def get_purchase_receipt_by_batch_id(db: Session, batch_id: int):
    statement = (
        select(PurchaseReceipt)
        .options(selectinload(PurchaseReceipt.lines))
        .where(PurchaseReceiptLine.batch_id == batch_id)
    )
    return db.scalar(statement)

def get_purchase_receipt_by_serial_id(db: Session, serial_id: int):
    statement = (
        select(PurchaseReceipt)
        .options(selectinload(PurchaseReceipt.lines))
        .where(PurchaseReceiptLine.serial_id == serial_id)
    )
    return db.scalar(statement)

def get_purchase_receipt_by_document_number(db: Session, document_number: str):
    statement = (
        select(PurchaseReceipt)
        .options(selectinload(PurchaseReceipt.lines))
        .where(PurchaseReceipt.document_number == document_number)
    )   
    return db.scalar(statement)

def create_purchase_receipt(db: Session, new_receipt: PurchaseReceipt, lines_data: list[dict]):
    new_data = PurchaseReceipt(**new_receipt)
    for line in lines_data:
        new_data.lines.append(PurchaseReceiptLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_purchase_receipt(db: Session, update_receipt: PurchaseReceipt, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_receipt.lines.clear()
        db.flush()
        for line in lines_data:
            update_receipt.lines.append(PurchaseReceiptLine(**line))
        db.commit()
        db.refresh(update_receipt)
        return update_receipt