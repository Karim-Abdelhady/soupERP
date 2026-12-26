from sqlalchemy.orm import Session
from sqlalchemy import select
from app.sales.pricing_rules.models import PricingRule
from app.sales.pricing_rules.schemas import Activation

def get_pricing_rules(db: Session):
    statement = select(PricingRule)
    return db.scalars(statement).all()

def get_pricing_rule_by_id(db: Session, rule_id: int):
    statement = select(PricingRule).where(PricingRule.id == rule_id)
    return db.scalar(statement)

def get_activated_pricing_rules(db: Session):
    statement = select(PricingRule).where(PricingRule.is_active == True)
    return db.scalars(statement).all()

def get_pricing_rules_by_item_id(db: Session, item_id: int):
    statement = select(PricingRule).where(PricingRule.item_id == item_id)
    return db.scalars(statement).all()

def get_pricing_rules_by_customer_group_id(db: Session, group_id: int):
    statement = select(PricingRule).where(PricingRule.customer_group_id == group_id)
    return db.scalars(statement).all()

def get_pricing_rules_by_customer_id(db: Session, customer_id: int):
    statement = select(PricingRule).where(PricingRule.customer_id == customer_id)
    return db.scalars(statement).all()

def get_pricing_rules_by_price_list_id(db: Session, list_id: int):
    statement = select(PricingRule).where(PricingRule.price_list_id == list_id)
    return db.scalars(statement).all()

def get_pricing_rule_by_name(db: Session, name: str):
    statement = select(PricingRule).where(PricingRule.name == name)
    return db.scalar(statement)

def create_pricing_rule(db: Session, new_rule: PricingRule):
    new_data = PricingRule(**new_rule)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_pricing_rule(db: Session, update_rule: PricingRule):
    db.commit()
    db.refresh(update_rule)
    return update_rule

def activate_pricing_rule(db: Session, activate: Activation):
    db.commit()
    db.refresh(activate)
    return activate