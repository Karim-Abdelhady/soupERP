from sqlalchemy.orm import Session
from sqlalchemy import select
from app.sales.customer_settings.territories.models import Territory
from app.sales.customer_settings.territories.schemas import Activation

def get_territories(db: Session):
    statement = select(Territory)
    return db.scalars(statement).all()

def get_territory_by_id(db: Session, territory_id: int):
    statement = select(Territory).where(Territory.id == territory_id)
    return db.scalar(statement)

def get_territory_by_name(db: Session, territory_name: str):
    statement = select(Territory).where(Territory.name == territory_name)
    return db.scalar(statement)

def get_activated_territories(db: Session):
    statement = select(Territory).where(Territory.is_active == True)
    return db.scalars(statement).all()

def create_territory(db: Session, new_territory: Territory):
    new_data = Territory(**new_territory)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_territory(db: Session, update_territory: Territory):
    db.commit()
    db.refresh(update_territory)
    return update_territory

def activate_territory(db: Session, activate: Activation):
    db.commit()
    db.refresh(activate)
    return activate