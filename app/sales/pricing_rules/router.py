from fastapi import APIRouter, Depends
from app.sales.pricing_rules import service
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List
from app.sales.pricing_rules.schemas import RuleCreate, RuleUpdate, RuleResponse, Activation

router = APIRouter()

@router.get("/pricingrules/", response_model = List[RuleResponse], tags = ["Pricing Rules"])
def get_pricing_rules(db: Session = Depends(get_db)):
    return service.get_pricing_rules(db)

@router.get("/pricingrules/activated", response_model = List[RuleResponse], tags = ["Pricing Rules"])
def get_activated_pricing_rules(db: Session = Depends(get_db)):
    return service.get_activated_pricing_rules(db)

@router.get("/pricingrules/{rule_id}", response_model = RuleResponse, tags = ["Pricing Rules"])
def get_pricing_rule(rule_id: int, db: Session = Depends(get_db)):
    return service.get_pricing_rule_by_id(db, rule_id)

@router.get("/pricingrules/items/{item_id}/", response_model = List[RuleResponse], tags = ["Pricing Rules"])
def get_pricing_rules_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_pricing_rules_by_item_id(db, item_id)

@router.get("/pricingrules/customergroups/{group_id}/", response_model = List[RuleResponse], tags = ["Pricing Rules"])
def get_pricing_rules_by_customer_group_id(group_id: int, db: Session = Depends(get_db)):
    return service.get_pricing_rules_by_customer_group_id(db, group_id)

@router.get("/pricingrules/customers/{customer_id}/", response_model = List[RuleResponse], tags = ["Pricing Rules"])
def get_pricing_rules_by_customer_id(customer_id: int, db: Session = Depends(get_db)):
    return service.get_pricing_rules_by_customer_id(db, customer_id)

@router.get("/pricingrules/pricelists/{list_id}/", response_model = List[RuleResponse], tags = ["Pricing Rules"])
def get_pricing_rules_by_price_list_id(list_id: int, db: Session = Depends(get_db)):
    return service.get_pricing_rules_by_price_list_id(db, list_id)

@router.post("/pricingrules/", response_model = RuleResponse, tags = ["Pricing Rules"])
def create_pricing_rule(new_rule: RuleCreate, db: Session = Depends(get_db)):
    return service.create_pricing_rule(db, new_rule)

@router.patch("/pricingrules/{rule_id}/", response_model = RuleResponse, tags = ["Pricing Rules"])
def update_pricing_rule(rule_id: int, update_rule: RuleUpdate, db: Session = Depends(get_db)):
    return service.update_pricing_rule(db, rule_id, update_rule)

@router.patch("/pricingrules/{rule_id}/activate/", response_model = RuleResponse, tags = ["Pricing Rules"])
def activate_pricing_rule(rule_id: int, activate: Activation, db: Session = Depends(get_db)):
    return service.activate_pricing_rule(db, rule_id, activate)