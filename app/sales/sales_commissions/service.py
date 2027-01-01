from fastapi import HTTPException, status
from app.sales.sales_commissions import repository
from app.systemadministration.employees import repository as empRepository
from sqlalchemy.orm import Session
from app.sales.sales_commissions.schemas import RuleCreate, PersonCreate, STACreate,RuleUpdate, PersonUpdate, ActivateCommissionRule, ActivateSalesPerson
from app.sales.sales_order import repository as soRepository
from decimal import Decimal
from app.sales.sales_order.enums import Status as soStatus
from app.sales.sales_commissions.enums import SalesCommissionStatus
from datetime import datetime, timezone

def get_sales_persons(db: Session):
    persons = repository.get_sales_persons(db)
    if not persons:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "no Sales Persons were found")
    return persons

def get_sales_person_by_id(db: Session, person_id: int):
    person = repository.get_sales_person_by_id(db, person_id)
    if person is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Person ID is not found")
    return person

def get_sales_person_by_employee_id(db: Session, employee_id: int):
    person = repository.get_sales_person_by_employee_id(db, employee_id)
    if person is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Employee ID is not linked with a Sales Person")
    return person

def get_activated_sales_persons(db: Session):
    persons = repository.get_activated_sales_persons(db)
    if not persons:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated sales persons were found")
    return persons

def get_sales_team_allocations(db: Session):
    allocations = repository.get_sales_team_allocations(db)
    if not allocations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No sales team allocations were found")
    return allocations

def get_sales_team_allocation_by_id(db: Session, allocation_id: int):
    allocation = repository.get_sales_team_allocation_by_id(db, allocation_id)
    if allocation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Team Allocation ID is not found")
    return allocation

def get_commission_rules(db: Session):
    rules = repository.get_commission_rules(db)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No commission rules were found")
    return rules

def get_commission_rule_by_id(db: Session, rule_id: int):
    rule = repository.get_commission_rule_by_id(db, rule_id)
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Commission Rule ID is not found")
    return rule

def get_activated_commission_rules(db: Session):
    rules = repository.get_activated_commission_rules(db)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "no activated commission rules were found")
    return rules

def create_sales_person(db: Session, new_person: PersonCreate):
    existing_sales_person = repository.get_sales_person_by_employee_id(db, new_person.employee_id)
    if existing_sales_person is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Person with Employee ID already exists")

    existing_email = repository.get_sales_person_by_email(db, new_person.email)
    if existing_email is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Email is not found or registered to another Sales Person")

    employee = empRepository.get_employee_by_employee_id(db, new_person.employee_id)
    if employee is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Employee ID is not found")

    new_data = {
        "employee_id": new_person.employee_id,
        "name": new_person.name,
        "email": new_person.email,
        "is_active": True
    }
    return repository.create_sales_person(db, new_data)

def get_sales_commissions(db: Session):
    commissions = repository.get_sales_commissions(db)
    if not commissions:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Sales Commissions were found")
    return commissions

def get_sales_commission_by_id(db: Session, commission_id: int):
    commission = repository.get_sales_commission_by_id(db, commission_id)
    if commission is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Commission ID is not found")
    return commission

def get_sales_commissions_by_sales_person_id(db: Session, person_id: int):
    commissions = repository.get_sales_commissions_by_sales_person_id(db, person_id)
    if not commissions:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Person ID does not have a sales commissions yet")
    return commissions

def get_sales_commissions_by_sales_order_id(db: Session, order_id: int):
    commissions = repository.get_sales_commissions_by_sales_order_id(db, order_id)
    if not commissions:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not linked with a Sales Commission")
    return commissions

def update_sales_person(db: Session, person_id: int, update_person: PersonUpdate):
    person = repository.get_sales_person_by_id(db, person_id)
    if person is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Person ID is not found")

    existing_sales_person = repository.get_sales_person_by_employee_id(db, update_person.employee_id)
    if existing_sales_person is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales person with Employee ID is already registered")

    existing_email = repository.get_sales_person_by_email(db, update_person.email)
    if existing_email is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Email is not found or registered to another Sales Person")

    update_data = update_person.model_dump(exclude_unset=True)
    update_data["is_active"] = True
    for key, value in update_data.items():
        setattr(person, key, value)

    return repository.update_sales_person(db, person)

def create_sales_team_allocation(db: Session, new_allocation: STACreate):
    assigned_sales_person_to_sales_order = repository.get_sales_team_allocation_by_sales_order_id(db, new_allocation.sales_person_id, new_allocation.sales_order_id)
    if assigned_sales_person_to_sales_order is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Person ID is already assigned to the Sales Order ID")

    sales_person = repository.get_sales_person_by_id(db, new_allocation.sales_person_id)
    if sales_person is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Person ID is not found")
    if not sales_person.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Person ID is inactive")

    sales_order = soRepository.get_sales_order_by_id(db, new_allocation.sales_order_id)
    if sales_order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")
    if sales_order.status != soStatus.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order ID is already submitted or cancelled")

    new_percentage = new_allocation.allocated_percentage
    if new_percentage < Decimal("0") or new_percentage > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated percentage must be between 0 and 100")

    if new_allocation.allocated_amount is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount gets computed when applying allocated percentage only")

    existing_allocated_percentage = repository.get_total_allocated_percentage_by_sales_order_id(db, new_allocation.sales_order_id)
    if existing_allocated_percentage + new_percentage > Decimal("100"):
        remaining = Decimal("100") - existing_allocated_percentage
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Total allocated percentage for Sales Order cannot exceed 100%")

    sales_order_subtotal_amount = sales_order.subtotal_amount
    allocated_amount = sales_order_subtotal_amount * (new_allocation.allocated_percentage / Decimal ("100"))

    new_data = {
        "sales_person_id": new_allocation.sales_person_id,
        "sales_order_id": new_allocation.sales_order_id,
        "allocated_percentage": new_percentage,
        "allocated_amount": allocated_amount
    }

    commission_rule = repository.get_recent_commission_rule(db, sales_order.order_date)
    if commission_rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    allocation = repository.create_sales_team_allocation(db, new_data)
    db.flush()

    commission_percentage = commission_rule.commission_percentage
    commission_base_amount = allocated_amount
    commission_amount = commission_base_amount * (commission_percentage/Decimal("100"))

    new_sales_commission_data = {
        "sales_person_id": new_allocation.sales_person_id,
        "commission_rule_id": commission_rule.id,
        "sales_order_id": sales_order.id,
        "sales_team_allocation_id": allocation.id,
        "eligible_sales_amount": sales_order.subtotal_amount,
        "allocated_percentage": new_percentage,
        "commission_base_amount": commission_base_amount,
        "commission_percentage": commission_percentage,
        "commission_amount": commission_amount,
        "status": SalesCommissionStatus.PENDING.value,
        "paid_at": None,
        "approved_by": None,
        "approved_at": None,
    }
    repository.create_sales_commission(db, new_sales_commission_data)
    db.commit()
    db.refresh(allocation)
    return allocation

def approve_commission(db: Session, commission_id: int):
    sales_commission = repository.get_sales_commission_by_id(db, commission_id)
    if sales_commission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "")

    if sales_commission.status != SalesCommissionStatus.PENDING.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Commission must be pending to approve")

    sales_commission.status = SalesCommissionStatus.APPROVED.value
    sales_commission.approved_by = "System"
    sales_commission.approved_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(sales_commission)
    return sales_commission

def allocate_commission(db: Session, commission_id: int):
    sales_commission = repository.get_sales_commission_by_id(db, commission_id)
    if sales_commission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Commission ID is not found")
    
    if sales_commission.status == SalesCommissionStatus.PAID.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Commission is already paid")

    if sales_commission.status != SalesCommissionStatus.APPROVED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Commission must be approved")

    sales_commission.status = SalesCommissionStatus.PAID.value
    sales_commission.paid_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(sales_commission)
    return sales_commission

def revise_commission(db: Session, commission_id: int):
    sales_commission = repository.get_sales_commission_by_id(db, commission_id)
    if sales_commission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Commission ID is not found")

    if sales_commission.status != SalesCommissionStatus.PAID.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Commission must be paid")

    sales_commission.status = SalesCommissionStatus.REVERSED.value
    sales_commission.paid_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(sales_commission)
    return sales_commission

def create_commission_rule(db: Session, new_rule: RuleCreate):
    existing_rule = repository.get_commission_rule_by_name(db, new_rule.rule_name)
    if existing_rule is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Commission Rule already exists")

    calculation_basis = getattr(new_rule.calculation_basis, "value", new_rule.calculation_basis)

    if new_rule.commission_percentage < Decimal("0") or new_rule.commission_percentage > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Commission Percentage must be between 0 and 100")

    new_data = {
        "rule_name": new_rule.rule_name,
        "calculation_basis": calculation_basis,
        "commission_percentage": new_rule.commission_percentage,
        "valid_from": new_rule.valid_from,
        "valid_until": new_rule.valid_until,
        "is_active": True
    }
    return repository.create_commission_rule(db, new_data)

def update_commission_rule(db: Session, rule_id: int, update_rule: RuleUpdate):
    rule = repository.get_commission_rule_by_id(db, rule_id)
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Commission Rule ID is not found")

    existing_rule = repository.get_commission_rule_by_name(db, rule.rule_name)
    if existing_rule is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Commission Rule already exists")

    if rule.commission_percentage < Decimal("0") or rule.commission_percentage > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Commission Percentage must be between 0 and 100")

    update_data = update_rule.model_dump(exclude_unset=True)
    update_data["is_active"] = True

    for key, value in update_data.items():
        setattr(rule, key, value)

    return repository.update_commission_rule(db, rule)

def activate_sales_person(db: Session, person_id: int, activation: ActivateSalesPerson):
    person = repository.get_sales_person_by_id(db, person_id)
    if person is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Person ID is not found")

    if activation.is_active is not None:
        person.is_active = activation.is_active

    return repository.get_activated_sales_persons(db, person)

def activate_commission_rule(db: Session, rule_id: int, activation: ActivateCommissionRule):
    rule = repository.get_commission_rule_by_id(db, rule_id)
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Commission Rule ID is not found")

    if activation.is_active is not None:
        rule.is_active = activation.is_active

    return repository.get_activated_commission_rules(db, rule)
    