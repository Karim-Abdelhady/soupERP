from app.accounting.foundations.company.models import Company
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.accounting.foundations.company.schemas import ActivateCompany

def get_companies(db: Session):
    statement = select(Company)
    return db.scalars(statement).all()

def get_company_by_id(db: Session, company_id: int):
    statement = (
        select(Company)
        .where(Company.id == company_id)
    )
    return db.scalar(statement)

def get_company_by_company_code(db: Session, code: str):
    statement = (
        select(Company)
        .where(Company.company_code == code)
    )
    return db.scalar(statement)

def get_company_by_vat(db: Session, vat: str):
    statement = (
        select(Company)
        .where(Company.vat_registeration_number == vat)
    )
    return db.scalar(statement)

def existing_company(db: Session, code: str, name: str, vat: str):
    statement = (
        select(Company)
        .where(
            Company.company_code == code,
            Company.company_name == name,
            Company.vat_registeration_number == vat
        )
    )
    return db.scalar(statement)

def create_company(db: Session, new_company: Company):
    new_data = Company(**new_company)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_company(db: Session, update_company: Company):
    db.commit()
    db.refresh(update_company)
    return update_company

def activate_company(db: Session, activate: ActivateCompany):
    db.commit()
    db.refresh(activate)
    return activate
