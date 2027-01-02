from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.accounting.foundations.fiscal_year import repository
from app.accounting.foundations.company import repository as companyRepository
from app.accounting.foundations.fiscal_year.schemas import YearCreate, YearUpdate
from datetime import timedelta, datetime, timezone

def get_fiscal_years(db: Session):
    years = repository.get_fiscal_years(db)
    if not years:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Fiscal Years were found")
    return years

def get_fiscal_year_by_id(db: Session, year_id: int):
    year = repository.get_fiscal_year_by_id(db, year_id)
    if year is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID is not found")
    return year

def get_current_fiscal_year_for_company_id(db: Session, company_id: int):
    company = repository.get_current_fiscal_year_for_company_id(db, company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID is not assigned for company ID")
    return company

def get_open_fiscal_years(db: Session):
    years = repository.get_open_fiscal_years(db)
    if not years:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No open fiscal years were found")
    return years

def get_closed_fiscal_years(db: Session):
    years = repository.get_closed_fiscal_years(db)
    if not years:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No closed fiscal years were found")
    return years

def get_activated_fiscal_years(db: Session):
    years = repository.get_activated_fiscal_years(db)
    if not years:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated fiscal years were found")
    return years

def get_deactivated_fiscal_years(db: Session):
    years = repository.get_deactivated_fiscal_years(db)
    if not years:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No deactivated fiscal years were found")
    return years

def create_fiscal_year(db: Session, new_year: YearCreate):
    existing_fiscal_year = repository.existing_fiscal_year(db, new_year.company_id, new_year.year_name, new_year.start_date)
    if existing_fiscal_year is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Fiscal Year already exists")

    company = companyRepository.get_company_by_id(db, new_year.company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
    if not company.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")
    active_fiscal_year = repository.get_active_fiscal_year_by_company_id(db, new_year.company_id)
    if active_fiscal_year is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company already has an activated fiscal year")

    start_date = new_year.start_date
    end_date = start_date + timedelta(days=364)

    if end_date.date() < start_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "End date cannot be before the start date")

    new_data = {
        "company_id": new_year.company_id,
        "year_name": new_year.year_name,
        "start_date": new_year.start_date,
        "end_date": end_date,
        "is_closed": False,
        "is_active": True,
        "created_at": datetime.now(timezone.utc)
    }

    return repository.create_fiscal_year(db, new_data)

def update_fiscal_year(db: Session, year_id: int, update_year: YearUpdate):
    year = repository.get_fiscal_year_by_id(db, year_id)
    if year is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID is not found")

    if year.company_id is not None:
        company = companyRepository.get_company_by_id(db, year.company_id)
        if company is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
        if not company.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")

    start_date = year.start_date
    end_date = start_date + timedelta(days=364)

    if end_date.date() < start_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "End date cannot be before start date")

    update_data = update_year.model_dump(exclude_unset=True)
    update_data["is_closed"] = False
    update_data["is_active"] = True

    for key, value in update_data.items():
        setattr(year, key, value)

    return repository.update_fiscal_year(db, year)

def reactivate_fiscal_year(db: Session, year_id: int):
    year = repository.get_fiscal_year_by_id(db, year_id)
    if year is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID is not found")
    if year.is_active:
        year.is_active = False
    else:
        year.is_active = True

    return repository.activate_fiscal_year(db, year)

def close_or_reopen_fiscal_year(db: Session, year_id: int):
    year = repository.get_fiscal_year_by_id(db, year_id)
    if year is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID is not found")

    if year.is_closed:
        year.is_closed = False
    else:
        year.is_closed = True

    return repository.close_or_reopen_fiscal_year (db, year)