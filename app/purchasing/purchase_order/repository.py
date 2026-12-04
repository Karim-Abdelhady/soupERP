from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.purchasing.purchase_order.models import PurchaseOrder, PurchaseOrderLine

def get_purchase_orders(db: Session):
    statement = (
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.lines))
    )
    return db.scalars(statement).all()

def get_purchase_order_by_id(db: Session, order_id: int):
    statement = (
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.lines))
        .where(PurchaseOrder.id == order_id)
    )
    return db.scalar(statement)

def get_purchase_order_by_document_number(db: Session, document_number: str):
    statement = (
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.lines))
        .where(PurchaseOrder.document_number == document_number)
    )
    return db.scalar(statement)

def get_purchase_order_line_by_id(db: Session, line_id: int) -> PurchaseOrderLine | None:
    statement = (
        db.query(PurchaseOrderLine)
        .filter(PurchaseOrderLine.id == line_id)
        .first()
    )
    return statement

def get_purchase_orders_by_item_id(db: Session, item_id: int):
    statement = (
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.lines))
        .where(PurchaseOrderLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_purchase_orders_by_warehouse_id(db: Session, warehouse_id: int):
    statement = (
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.lines))
        .where(PurchaseOrderLine.warehouse_id == warehouse_id)
    )
    return db.scalars(statement).all()

def create_purchase_order(db: Session, new_order: PurchaseOrder, lines_data: list[dict]):
    new_data = PurchaseOrder(**new_order)
    for line in lines_data:
        new_data.lines.append(PurchaseOrderLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_purchase_order(db: Session, update_order: PurchaseOrder, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_order.lines.clear()
        db.flush()
        for line in lines_data:
            update_order.lines.append(PurchaseOrderLine(**line))
        db.commit()
        db.refresh(update_order)
        return update_order