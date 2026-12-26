from sqlalchemy.orm import Session
from app.sales.price_lists.models import PriceList, ItemPrice
from sqlalchemy import select, or_
from app.sales.price_lists.schemas import ActivateList, ActivatePrice
from decimal import Decimal
from datetime import datetime

def get_price_lists(db: Session):
    statement = select(PriceList)
    return db.scalars(statement).all()

def get_price_list_by_id(db: Session, list_id: int):
    statement = select(PriceList).where(PriceList.id == list_id)
    return db.scalar(statement)

def get_price_list_by_name(db: Session, list_name: str):
    statement = select(PriceList).where(PriceList.name == list_name)
    return db.scalar(statement)

def get_activated_price_lists(db: Session):
    statement = select(PriceList).where(PriceList.is_active == True)
    return db.scalars(statement).all()

def create_price_list(db: Session, new_list: PriceList):
    new_data = PriceList(**new_list)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_price_list(db: Session, update_list: PriceList):
    db.commit()
    db.refresh(update_list)
    return update_list

def get_item_prices(db: Session):
    statement = select(ItemPrice)
    return db.scalars(statement).all()

def get_item_price_by_id(db: Session, price_id: int):
    statement = select(ItemPrice).where(ItemPrice.id == price_id)
    return db.scalar(statement)

def get_item_prices_by_item_id(db: Session, item_id: int):
    statement = select(ItemPrice).where(ItemPrice.item_id == item_id)
    return db.scalars(statement).all()

def resolve_item_price(db: Session, *, item_id: int, price_list_id: int, uom_id: int, quantity: Decimal, as_of: datetime) -> ItemPrice | None:
    statement = (
        select(ItemPrice)
        .where(
            ItemPrice.item_id == item_id,
            ItemPrice.price_list_id == price_list_id,
            ItemPrice.uom_id == uom_id,
            ItemPrice.is_active.is_(True),
            ItemPrice.valid_from <= as_of,
            or_(ItemPrice.valid_until.is_(None), ItemPrice.valid_until >= as_of),
            or_(ItemPrice.min_quantity.is_(None), ItemPrice.min_quantity <= quantity)
        )
        .order_by(
            ItemPrice.min_quantity.desc().nullslast(),
            ItemPrice.valid_from.desc(),
            ItemPrice.valid_from.desc(),
            ItemPrice.id.desc()
        )
    )
    return db.scalars(statement).first()

def get_activated_item_prices(db: Session):
    statement = select(ItemPrice).where(ItemPrice.is_active == True)
    return db.scalars(statement).all()

def create_item_price(db: Session, new_price: ItemPrice):
    new_data = ItemPrice(**new_price)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_item_price(db: Session, update_price: ItemPrice):
    db.commit()
    db.refresh(update_price)
    return update_price

def activate_price_list(db: Session, activation: ActivateList):
    db.commit()
    db.refresh(activation)
    return activation

def activate_item_price(db: Session, activation: ActivatePrice):
    db.commit()
    db.refresh(activation)
    return activation

