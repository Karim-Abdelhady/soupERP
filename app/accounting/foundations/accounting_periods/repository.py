from sqlalchemy.orm import Session
from sqlalchemy import select
from app.accounting.foundations.accounting_periods.models import AccountingPeriod
from app.accounting.foundations.accounting_periods.enums import Status

def get_accounting_periods(db: Session):
    statement = (
        select(AccountingPeriod)
    )
    return db.scalars(statement).all()

def get_accounting_period_by_id(db: Session, period_id: int):
    statement = (
        select(AccountingPeriod)
        .where(AccountingPeriod.id == period_id)
    )
    return db.scalar(statement)

def get_accounting_periods_for_company_id(db: Session, company_id: int):
    statement = (
        select(AccountingPeriod)
        .where(AccountingPeriod.company_id == company_id)
    )
    return db.scalars(statement).all()

def get_open_accounting_periods_for_company_id(db: Session, company_id: int):
    statement = (
        select(AccountingPeriod)
        .where(
            AccountingPeriod.company_id == company_id,
            AccountingPeriod.status == Status.OPEN.value
        )
    )
    return db.scalars(statement).all()

def get_closed_accounting_periods_for_company_id(db: Session, company_id: int):
    statement = (
        select(AccountingPeriod)
        .where(
            AccountingPeriod.company_id == company_id,
            AccountingPeriod.status == Status.CLOSED.value
        )
    )
    return db.scalars(statement).all()

def get_accounting_periods_for_fiscal_year_id(db: Session, year_id: int):
    statement = (
        select(AccountingPeriod)
        .where(AccountingPeriod.fiscal_year_id == year_id)
    )
    return db.scalars(statement).all()

def existing_accounting_period(db: Session, company_id: int, year_id: int, period_name: str):
    statement = (
        select(AccountingPeriod)
        .where(
            AccountingPeriod.company_id == company_id,
            AccountingPeriod.fiscal_year_id == year_id,
            AccountingPeriod.period_name == period_name,
            AccountingPeriod.status == Status.OPEN.value
        )
        .limit(1)
    )
    return db.scalar(statement)

def get_open_accounting_periods(db: Session):
    statement = (
        select(AccountingPeriod)
        .where(AccountingPeriod.status == Status.OPEN.value)
    )
    return db.scalars(statement).all()

def get_closed_accounting_periods(db: Session):
    statement = (
        select(AccountingPeriod)
        .where(AccountingPeriod.status == Status.CLOSED.value)
    )
    return db.scalars(statement).all()

def create_accounting_periods(db: Session, new_period: AccountingPeriod):
    new_data = AccountingPeriod(**new_period)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_accounting_periods(db: Session, update_period: AccountingPeriod):
    db.commit()
    db.refresh(update_period)
    return update_period

def close_and_reopen_accounting_periods(db: Session, reopen: AccountingPeriod):
    db.commit()
    db.refresh(reopen)
    return reopen