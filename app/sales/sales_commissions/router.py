from fastapi import Depends, APIRouter
from app.sales.sales_commissions.schemas import RuleResponse, PersonResponse, STAResponse, RuleCreate, PersonCreate, STACreate, STAUpdate, RuleUpdate, PersonUpdate, ActivateCommissionRule, ActivateSalesPerson, CommissionResponse
from typing import List
from sqlalchemy.orm import Session
from app.sales.sales_commissions import service
from database.database import get_db

router = APIRouter()

@router.get("/salespersons/", response_model = List[PersonResponse], tags = ["Sales Persons"])
def get_sales_persons(db: Session = Depends(get_db)):
    return service.get_sales_persons(db)

@router.get("/salespersons/activated/", response_model = List[PersonResponse], tags = ["Sales Persons"])
def get_activated_sales_persons(db: Session = Depends(get_db)):
    return service.get_activated_sales_persons(db)

@router.get("/salespersons/{person_id}/", response_model = PersonResponse, tags = ["Sales Persons"])
def get_sales_person_by_id(person_id: int, db: Session = Depends(get_db)):
    return service.get_sales_person_by_id(db, person_id)

@router.get("/salespersons/employees/{employee_id}/", response_model = PersonResponse, tags = ["Sales Persons"])
def get_sales_person_by_employee_id(employee_id: int, db: Session = Depends(get_db)):
    return service.get_sales_person_by_employee_id(db, employee_id)

@router.get("/salesteamallocations/", response_model = List[STAResponse], tags = ["Sales Team Allocations"])
def get_sales_team_allocations(db: Session = Depends(get_db)):
    return service.get_sales_team_allocations(db)

@router.get("/salesteamallocations/{allocation_id}/", response_model = STAResponse, tags = ["Sales Team Allocations"])
def get_sales_team_allocation_by_id(allocation_id: int, db: Session = Depends(get_db)):
    return service.get_sales_team_allocation_by_id(db, allocation_id)

@router.get("/commissionrules/", response_model = List[RuleResponse], tags = ["Commission Rules"])
def get_commission_rules(db: Session = Depends(get_db)):
    return service.get_commission_rules(db)

@router.get("/commissionrules/activated/", response_model = List[RuleResponse], tags = ["Commission Rules"])
def get_activated_commission_rules(db: Session = Depends(get_db)):
    return service.get_activated_commission_rules(db)

@router.get("/commissionrules/{rule_id}/", response_model = RuleResponse, tags = ["Commission Rules"])
def get_commission_rule_by_id(rule_id: int, db: Session = Depends(get_db)):
    return service.get_commission_rule_by_id(db, rule_id)

@router.get("/salescommissions/", response_model = List[CommissionResponse], tags = ["Sales Commission"])
def get_sales_commissions(db: Session = Depends(get_db)):
    return service.get_sales_commissions(db)

@router.get("/salescommissions/{commission_id}/", response_model = CommissionResponse, tags = ["Sales Commission"])
def get_sales_commission_by_id(commission_id: int, db: Session = Depends(get_db)):
    return service.get_sales_commission_by_id(db, commission_id)

@router.get("/salespersons/{person_id}/salescommissions/", response_model = List[CommissionResponse], tags = ["Sales Commission"])
def get_sales_commissions_by_sales_person_id(person_id: int, db: Session = Depends(get_db)):
    return service.get_sales_commissions_by_sales_person_id(db, person_id)

@router.get("/salesorders/{order_id}/salescommissions/", response_model = List[CommissionResponse], tags = ["Sales Commission"])
def get_sales_commissions_by_sales_order_id(order_id: int, db: Session = Depends(get_db)):
    return service.get_sales_commissions_by_sales_order_id(db, order_id)

@router.post("/salespersons/", response_model = PersonResponse, tags = ["Sales Persons"])
def create_sales_person(new_person: PersonCreate, db: Session = Depends(get_db)):
    return service.create_sales_person(db, new_person)

@router.patch("/salespersons/{person_id}/", response_model = PersonResponse, tags = ["Sales Persons"])
def update_sales_person(person_id: int, update_person: PersonUpdate, db: Session = Depends(get_db)):
    return service.update_sales_person(db, person_id, update_person)

@router.post("/salesteamallocations/", response_model = STAResponse, tags = ["Sales Team Allocations"])
def create_sales_team_allocation(new_allocation: STACreate, db: Session = Depends(get_db)):
    return service.create_sales_team_allocation(db, new_allocation)

@router.post("/salesscommissions/{commission_id}/approve/", response_model = CommissionResponse, tags = ["Sales Commission"])
def approve_commission(commission_id: int, db: Session = Depends(get_db)):
    return service.approve_commission(db, commission_id)

@router.post("/salescommissions/{commission_id}/revise/", response_model = CommissionResponse, tags = ["Sales Commission"])
def revise_commission(commission_id: int, db: Session = Depends(get_db)):
    return service.revise_commission(db, commission_id)

@router.post("/salescommissions/{commission_id}/allocate/", response_model = CommissionResponse, tags = ["Sales Commission"])
def allocate_commission(commission_id: int,  db: Session = Depends(get_db)):
    return service.allocate_commission(db, commission_id)

@router.post("/commissionrules/", response_model = RuleResponse, tags = ["Commission Rules"])
def create_commission_rule(new_rule: RuleCreate, db: Session = Depends(get_db)):
    return service.create_commission_rule(db, new_rule)

@router.patch("/commissionrules/{rule_id}", response_model = RuleResponse, tags = ["Commission Rules"])
def update_commission_rule(rule_id: int, update_rule: RuleUpdate, db: Session = Depends(get_db)):
    return service.update_commission_rule(db, rule_id, update_rule)

@router.patch("/salespersons/{person_id}/activate/", response_model = PersonResponse, tags = ["Sales Persons"])
def activate_sales_person(person_id: int, activation: ActivateSalesPerson, db: Session = Depends(get_db)):
    return service.activate_sales_person(db, person_id, activation)

@router.patch("/commissionrules/{rule_id}/activate/", response_model = RuleResponse, tags = ["Commission Rules"])
def activate_commission_rule(rule_id: int, activation: ActivateCommissionRule, db: Session = Depends(get_db)):
    return service.activate_commission_rule(db, rule_id, activation)