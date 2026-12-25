from sqlalchemy.orm import Session
from sqlalchemy import select
from app.sales.customer_settings.customer_groups.models import CustomerGroup
from app.sales.customer_settings.customer_groups.schemas import Activation

def get_customer_groups(db: Session):
    statement = select(CustomerGroup)
    return db.scalars(statement).all()

def get_customer_group_by_id(db: Session, group_id: int):
    statement = select(CustomerGroup).where(CustomerGroup.id == group_id)
    return db.scalar(statement)

def get_customer_group_by_name(db: Session, group_name: str):
    statement = select(CustomerGroup).where(CustomerGroup.name == group_name)
    return db.scalar(statement)

def get_customer_group_by_group_id(db: Session, group_id: int):
    statement = select(CustomerGroup).where(CustomerGroup.parent_group_id == group_id)
    return db.scalar(statement)

def get_activated_customer_groups(db: Session):
    statement = select(CustomerGroup).where(CustomerGroup.is_active == True)
    return db.scalars(statement).all()

def create_customer_group(db: Session, new_group: CustomerGroup):
    new_data = CustomerGroup(**new_group)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_customer_group(db: Session, update_group: CustomerGroup):
    db.commit()
    db.refresh(update_group)
    return update_group

def activate_customer_group(db: Session, activate: Activation):
    db.commit()
    db.refresh(activate)
    return activate