from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.sales.sales_order.models import SalesOrder, SalesOrderLine
from decimal import Decimal
from app.sales.sales_order.enums import Status

def get_sales_orders(db: Session):
    statement = (
        select(SalesOrder)
        .options(selectinload(SalesOrder.lines))
    )
    return db.scalars(statement).all()

def get_sales_order_by_id(db: Session, order_id: int):
    statement = (
        select(SalesOrder)
        .options(selectinload(SalesOrder.lines))
        .where(SalesOrder.id == order_id)
    )
    return db.scalar(statement)

def get_sales_order_line_by_id(db: Session, line_id: int) -> SalesOrderLine | None:
    statement = (
        select(SalesOrderLine)
        .where(SalesOrderLine.id == line_id)
    )
    return db.scalar(statement)

def get_sales_order_by_document_number(db: Session, document_number: str):
    statement = (
        select(SalesOrder)
        .options(selectinload(SalesOrder.lines))
        .where(SalesOrder.document_number == document_number)
    )
    return db.scalar(statement)

def get_sales_orders_by_customer_id(db: Session, customer_id: int):
    statement = (
        select(SalesOrder)
        .options(selectinload(SalesOrder.lines))
        .where(SalesOrder.customer_id == customer_id)
    )
    return db.scalars(statement).all()

def get_sales_orders_by_sales_quotation_id(db: Session, quotation_id: int):
    statement = (
        select(SalesOrder)
        .options(selectinload(SalesOrder.lines))
        .where(SalesOrder.sales_quotation_id == quotation_id)
    )
    return db.scalars(statement).all()

def get_sales_orders_by_item_id(db: Session, item_id: int):
    statement = (
        select(SalesOrder)
        .options(selectinload(SalesOrder.lines))
        .where(SalesOrderLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_sales_orders_by_warehouse_id(db: Session, warehouse_id: int):
    statement = (
        select(SalesOrder)
        .options(selectinload(SalesOrder.lines))
        .where(SalesOrderLine.warehouse_id == warehouse_id)
    )
    return db.scalars(statement).all()

def create_sales_order(db: Session, new_order: SalesOrder, lines_data: list[dict]):
    new_data = SalesOrder(**new_order)
    for line in lines_data:
        new_data.lines.append(SalesOrderLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_sales_order(db: Session, update_order: SalesOrder, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_order.lines.clear()
        db.flush()
        for line in lines_data:
            update_order.lines.append(SalesOrderLine(**line))
        db.commit()
        db.refresh(update_order)
        return update_order