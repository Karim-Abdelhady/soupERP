from sqlalchemy.orm import Session
from sqlalchemy import select
from app.sales.sales_pricing_history.models import CustomerItemPrice
from datetime import datetime
from app.sales.sales_pricing_history.schemas import Activation

def get_customer_item_prices(db: Session):
    statement = (
        select(CustomerItemPrice)
    )
    return db.scalars(statement)

def get_customer_item_price_by_id(db: Session, price_id: int):
    statement = (
        select(CustomerItemPrice)
        .where(CustomerItemPrice.id == price_id)
    )
    return db.scalar(statement)

def get_customer_item_prices_by_customer_id(db: Session, customer_id: int):
    statement = (
        select(CustomerItemPrice)
        .where(CustomerItemPrice.customer_id == customer_id)
    )
    return db.scalars(statement).all()

def get_customer_item_prices_by_item_id(db: Session, item_id: int):
    statement = (
        select(CustomerItemPrice)
        .where(CustomerItemPrice.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_activated_item_prices(db: Session):
    statement = (
        select(CustomerItemPrice)
        .where(CustomerItemPrice.is_active == True)
    )
    return db.scalars(statement).all()

def resolve_unit_price_from_cip(db: Session, customer_id: int, item_id: int, currency_id: int, uom_id: int, min_quantity: int, as_of: datetime) -> CustomerItemPrice | None:
    statement = (
        select(CustomerItemPrice)
        .where(
            CustomerItemPrice.customer_id == customer_id,
            CustomerItemPrice.item_id == item_id,
            CustomerItemPrice.currency_id == currency_id,
            CustomerItemPrice.uom_id == uom_id,
            CustomerItemPrice.min_quantity <= min_quantity,
            CustomerItemPrice.valid_from <= as_of,
            CustomerItemPrice.valid_until >= as_of,
            CustomerItemPrice.is_active.is_(True)
        )
        .order_by(
            CustomerItemPrice.min_quantity.desc(),
            CustomerItemPrice.valid_from.desc(),
            CustomerItemPrice.id.desc()
        )
        .limit(1)
    )
    return db.scalar(statement)

def create_customer_item_price(db: Session, new_cip: CustomerItemPrice):
    new_data = CustomerItemPrice(**new_cip)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_customer_item_price(db: Session, update_cip: CustomerItemPrice):
    db.commit()
    db.refresh(update_cip)
    return update_cip

def activate_customer_item_price(db: Session, activate: Activation):
    db.commit()
    db.refresh(activate)
    return activate