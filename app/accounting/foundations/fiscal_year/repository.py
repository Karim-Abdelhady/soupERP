from sqlalchemy.orm import Session
from sqlalchemy import select
from app.accounting.foundations.fiscal_year.models import FiscalYear
from app.accounting.foundations.fiscal_year.schemas import Activation, OpenCloseYear
from datetime import datetime

def get_fiscal_years(db: Session):
    statement = (
        select(FiscalYear)
    )
    return db.scalars(statement).all()

def get_fiscal_year_by_id(db: Session, year_id: int):
    statement = (
        select(FiscalYear)
        .where(FiscalYear.id == year_id)
    )
    return db.scalar(statement)

def get_current_fiscal_year_for_company_id(db: Session, company_id: int):
    statement = (
        select(FiscalYear)
        .where(
            FiscalYear.company_id == company_id
        )
    )
    return db.scalar(statement)

def get_active_fiscal_year_by_company_id(db: Session, company_id: int) -> FiscalYear | None:
    statement = (
        select(FiscalYear)
        .where(
            FiscalYear.company_id == company_id,
            FiscalYear.is_active.is_(True)
        )
        .order_by(FiscalYear.start_date.desc(), FiscalYear.id.desc())
        .limit(1)
    )
    return db.scalar(statement)


def get_open_fiscal_years(db: Session):
    statement = (
        select(FiscalYear)
        .where(FiscalYear.is_closed.is_(False))
    )
    return db.scalars(statement).all()

def get_closed_fiscal_years(db: Session):
    statement = (
        select(FiscalYear)
        .where(FiscalYear.is_closed.is_(True))
    )
    return db.scalars(statement).all()

def get_activated_fiscal_years(db: Session):
    statement = (
        select(FiscalYear)
        .where(FiscalYear.is_active.is_(True))
    )
    return db.scalars(statement).all()

def get_deactivated_fiscal_years(db: Session):
    statement = (
        select(FiscalYear)
        .where(FiscalYear.is_active.is_(False))
    )
    return db.scalars(statement).all()

def existing_fiscal_year(db: Session, company_id: int, name: str, as_of: datetime) -> FiscalYear | None:
    statement = (
        select(FiscalYear)
        .where(
            FiscalYear.company_id == company_id,
            FiscalYear.year_name == name,
            FiscalYear.start_date == as_of,
            FiscalYear.is_closed.is_(False),
            FiscalYear.is_active.is_(True)
        )
        .limit(1)
    )
    return db.scalar(statement)

def create_fiscal_year(db: Session, new_year: FiscalYear):
    new_data = FiscalYear(**new_year)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_fiscal_year(db: Session, update_year: FiscalYear):
    db.commit()
    db.refresh(update_year)
    return update_year

def activate_fiscal_year(db: Session, activate: FiscalYear):
    db.commit()
    db.refresh(activate)
    return activate

def close_or_reopen_fiscal_year(db: Session, reopen: FiscalYear):
    db.commit()
    db.refresh(reopen)
    return reopen
