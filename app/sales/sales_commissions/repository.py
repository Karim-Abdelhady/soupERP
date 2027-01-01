from app.sales.sales_commissions.models import SalesPerson, SalesTeamAllocation, CommissionRule, SalesCommission
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from datetime import datetime, timezone
from decimal import Decimal

def get_sales_persons(db: Session):
    statement = (
        select(SalesPerson)
    )
    return db.scalars(statement).all()

def get_sales_person_by_id(db: Session, person_id: int):
    statement = (
        select(SalesPerson)
        .where(SalesPerson.id == person_id)
    )
    return db.scalar(statement)

def get_sales_person_by_employee_id(db: Session, employee_id: int):
    statement = (
        select(SalesPerson)
        .where(SalesPerson.employee_id == employee_id)
    )
    return db.scalar(statement)

def get_sales_person_by_email(db: Session, email: str):
    statement = (
        select(SalesPerson)
        .where(SalesPerson.email == email)
    )
    return db.scalar(statement)

def get_activated_sales_persons(db: Session):
    statement = (
        select(SalesPerson)
        .where(SalesPerson.is_active == True)
    )
    return db.scalars(statement).all()

def get_sales_team_allocations(db: Session):
    statement = (
        select(SalesTeamAllocation)
    )
    return db.scalars(statement).all()

def get_sales_team_allocation_by_id(db: Session, allocation_id: int):
    statement = (
        select(SalesTeamAllocation)
        .where(SalesTeamAllocation.id == allocation_id)
    )
    return db.scalar(statement)

def get_sales_team_allocation_by_sales_order_id(db: Session, person_id: int, order_id: int):
    statement = (
        select(SalesTeamAllocation)
        .where(
            SalesTeamAllocation.sales_person_id == person_id,
            SalesTeamAllocation.sales_order_id == order_id
        )
    )
    return db.scalar(statement)

def get_total_allocated_percentage_by_sales_order_id(db: Session, order_id: int) -> Decimal:
    rows = db.scalars(
        select(SalesTeamAllocation.allocated_percentage).where(SalesTeamAllocation.sales_order_id == order_id)
    ).all()
    return sum((Decimal(x) for x in rows), Decimal("0"))

def get_commission_rules(db: Session):
    statement = (
        select(CommissionRule)
    )
    return db.scalars(statement).all()

def get_recent_commission_rule(db: Session, as_of: datetime | None = None) -> CommissionRule | None:
    current_date = as_of or datetime.now(timezone.utc)
    statement = (
        select(CommissionRule)
        .where(
            CommissionRule.is_active == True,
            CommissionRule.valid_from <= current_date,
            CommissionRule.valid_until >= current_date
        )
        .order_by(
            CommissionRule.valid_from.desc(),
            CommissionRule.id.desc()
        )
    )
    return db.scalar(statement)

def get_commission_rule_by_id(db: Session, rule_id: int):
    statement = (
        select(CommissionRule)
        .where(CommissionRule.id == rule_id)
    )
    return db.scalar(statement)

def get_commission_rule_by_name(db: Session, rule_name: str):
    statement = (
        select(CommissionRule)
        .where(CommissionRule.rule_name == rule_name)
    )
    return db.scalar(statement)

def get_activated_commission_rules(db: Session):
    statement = (
        select(CommissionRule)
        .where(CommissionRule.is_active == True)
    )
    return db.scalars(statement).all()

def create_sales_person(db: Session, new_person: SalesPerson):
    new_data = SalesPerson(**new_person)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_sales_person(db: Session, update_person: SalesPerson):
    db.commit()
    db.refresh(update_person)
    return update_person

def create_sales_team_allocation(db: Session, new_allocation: SalesTeamAllocation):
    new_data = SalesTeamAllocation(**new_allocation)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_sales_team_allocation(db: Session, update_allocation: SalesTeamAllocation):
    db.commit()
    db.refresh(update_allocation)
    return update_allocation

def create_commission_rule(db: Session, new_rule: CommissionRule):
    new_data = CommissionRule(**new_rule)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_comission_rule(db: Session, update_rule: CommissionRule):
    db.commit()
    db.refresh(update_rule)
    return update_rule

def get_sales_commissions(db: Session):
    statement = (
        select(SalesCommission)
    )
    return db.scalars(statement).all()

def get_sales_commission_by_id(db: Session, commission_id: int):
    statement = (
        select(SalesCommission)
        .where(SalesCommission.id == commission_id)
    )
    return db.scalar(statement)

def get_sales_commissions_by_sales_person_id(db: Session, person_id: int):
    statement = (
        select(SalesCommission)
        .where(SalesCommission.sales_person_id == person_id)
    )
    return db.scalars(statement).all()

def get_sales_commissions_by_sales_order_id(db: Session, order_id: int):
    statement = (
        select(SalesCommission)
        .where(SalesCommission.sales_order_id == order_id)
    )
    return db.scalars(statement).all()

def create_sales_commission(db: Session, new_commission: SalesCommission):
    new_data = SalesCommission(**new_commission)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

