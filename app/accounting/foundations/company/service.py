from app.accounting.foundations.company.schemas import CompanyCreate, CompanyUpdate, ActivateCompany
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.accounting.foundations.company import repository
from app.systemadministration.currencies import repository as currencyRepository
from datetime import datetime, timezone

def get_companies(db: Session):
    companies = repository.get_companies(db)
    if not companies:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Companies were found")
    return companies

def get_company_by_id(db: Session, company_id: int):
    company = repository.get_company_by_id(db, company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
    return company

def get_company_by_company_code(db: Session, code: str):
    company = repository.get_company_by_company_code(db, code)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company with Code is not found")
    return company

def get_company_by_vat(db: Session, vat: str):
    company = repository.get_company_by_vat(db, vat)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company with VAT is not found")
    return company

def create_company(db: Session, new_company: CompanyCreate):
    existing_company = repository.existing_company(db, new_company.company_code, new_company.company_name, new_company.vat_registereation_number)
    if existing_company is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company with code, name, VAT already exists")

    currency = currencyRepository.get_currency_by_id(db, new_company.default_currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    new_data = {
        "company_code": new_company.company_code,
        "company_name": new_company.company_name,
        "vat_registeration_number": new_company.vat_registereation_number,
        "default_currency_id": new_company.default_currency_id,
        "country": new_company.country,
        "address": new_company.address,
        "phone": new_company.phone,
        "email": new_company.email,
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": None
    }
    return repository.create_company(db, new_data)

def update_company(db: Session, company_id: int, update_company: CompanyUpdate):
    company = repository.get_company_by_id(db, company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
    if not company.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")

    if company.default_currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, company.id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    update_data = update_company.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now(timezone.utc)

    for key, value in update_data.items():
        setattr(company, key, value)

    return repository.update_company(db, company)

def activate_company(db: Session, company_id: int, activate: ActivateCompany):
    company = repository.get_company_by_id(db, company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")

    if activate.is_active is not None:
        company.is_active = activate.is_active

    company.updated_at = datetime.now(timezone.utc)

    return repository.activate_company(db, company)