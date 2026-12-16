from sqlalchemy.orm import Session
from sqlalchemy import select
from app.purchasing.supplier_item.models import SupplierItem
from app.purchasing.supplier_item.schemas import Activation

def get_supplier_items(db: Session):
    statement = select(SupplierItem)
    return db.scalars(statement).all()

def get_supplier_item_by_id(db: Session, supplier_item_id: int):
    statement = (
        select(SupplierItem)
        .where(SupplierItem.id == supplier_item_id)
    )
    return db.scalar(statement)

def get_supplier_items_by_supplier_id(db: Session, supplier_id: int):
    statement = (
        select(SupplierItem)
        .where(SupplierItem.supplier_id == supplier_id)
    )
    return db.scalars(statement).all()

def get_supplier_items_by_item_id(db: Session, item_id: int):
    statement = (
        select(SupplierItem)
        .where(SupplierItem.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_supplier_item_by_supplier_and_item(db: Session, supplier_id: int, item_id: int):
    statement = (
        select(SupplierItem)
        .where(
            SupplierItem.supplier_id == supplier_id,
            SupplierItem.item_id == item_id
        )
    )
    return db.scalar(statement)

def get_activated_supplier_items(db: Session):
    statement = (
        select(SupplierItem)
        .where(SupplierItem.is_active == True)
    )
    return db.scalars(statement).all()

def create_supplier_item(db: Session, new_supplier: SupplierItem):
    new_data = SupplierItem(**new_supplier)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_supplier_item(db: Session, update_supplier: SupplierItem):
    db.commit()
    db.refresh(update_supplier)
    return update_supplier

def activate_supplier_item(db: Session, activate: Activation):
    db.commit()
    db.refresh(activate)
    return activate