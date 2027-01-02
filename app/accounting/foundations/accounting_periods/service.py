from fastapi import HTTPException, status
from app.accounting.foundations.accounting_periods import repository
from app.accounting.foundations.company import repository as companyRepository
from app.accounting.foundations.fiscal_year import repository as fyRepository
from sqlalchemy.orm import Session
from app.accounting.foundations.accounting_periods.schemas import PeriodCreate, PeriodResponse, PeriodUpdate
from app.accounting.foundations.accounting_periods.enums import Status
from datetime import datetime, timezone

def get_accounting_periods(db: Session):
    periods = repository.get_accounting_periods(db)
    if not periods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No accounting periods were found")
    return periods

def get_accounting_period_by_id(db: Session, period_id: int):
    period = repository.get_accounting_period_by_id(db, period_id)
    if period is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Accounting Period ID is not found")
    return period

def get_accounting_periods_for_company_id(db: Session, company_id: int):
    periods = repository.get_accounting_periods_for_company_id(db, company_id)
    if not periods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID does not have accounting periods")
    return periods

def get_open_accounting_periods_for_company_id(db: Session, company_id: int):
    periods = repository.get_open_accounting_periods_for_company_id(db, company_id)
    if not periods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No open accounting periods for company ID")
    return periods

def get_closed_accounting_periods_for_company_id(db: Session, company_id: int):
    periods = repository.get_closed_accounting_periods_for_company_id(db, company_id)
    if not periods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No closed accounting periods for company ID")
    return periods

def get_accounting_periods_for_fiscal_year_id(db: Session, year_id: int):
    periods = repository.get_accounting_periods_for_fiscal_year_id(db, year_id)
    if not periods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID does not have accounting periods")
    return periods

def get_open_accounting_periods(db: Session):
    periods = repository.get_open_accounting_periods(db)
    if not periods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No open accounting periods were found")
    return periods

def get_closed_accounting_periods(db: Session):
    periods = repository.get_closed_accounting_periods(db)
    if not periods:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No closed account periods were found")
    return periods

def create_accounting_period(db: Session, new_period: PeriodCreate):
    existing_account_period = repository.existing_accounting_period(db, new_period.company_id, new_period.fiscal_year_id, new_period.period_name)
    if existing_account_period is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "An open accounting period with name, company, and fiscal year already exists")
    
    company = companyRepository.get_company_by_id(db, new_period.company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
    if not company.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")

    fiscal_year = fyRepository.get_fiscal_year_by_id(db, new_period.fiscal_year_id)
    if fiscal_year is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID is not found")
    if not fiscal_year.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Fiscal Year ID is inactive")

    if new_period.end_date.date() < new_period.start_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "End date cannot be before start date")

    if new_period.start_date.date() < fiscal_year.start_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Start date cannot be before fiscal year's start date")

    if new_period.end_date.date() > fiscal_year.end_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "End date cannot be after fiscal year's after date")

    new_data = {
        "company_id": new_period.company_id,
        "fiscal_year_id": new_period.fiscal_year_id,
        "period_name": new_period.period_name,
        "start_date": new_period.start_date,
        "end_date": new_period.end_date,
        "status": Status.OPEN.value,
        "closed_by": None,
        "closed_at": None
    }

    return repository.create_accounting_periods(db, new_data)

def update_accounting_period(db: Session, period_id: int, update_period: PeriodUpdate):
    period = repository.get_accounting_period_by_id(db, period_id)
    if period is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Accounting Period ID is not found")
    if period.status == Status.CLOSED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Accounting Period is already closed")

    if period.company_id is not None:
        company = companyRepository.get_company_by_id(db, period.company_id)
        if company is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
        if not company.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")

    if period.fiscal_year_id is not None:
        fiscal_year = fyRepository.get_fiscal_year_by_id(db, period.fiscal_year_id)
        if fiscal_year is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Fiscal Year ID is not found")
        if not fiscal_year.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Fiscal Year ID is inactive")

    if period.end_date.date() < period.start_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "End date cannot be before start date")

    if period.start_date.date() < fiscal_year.start_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Start date cannot be before fiscal year's start date")

    if period.end_date.date() > fiscal_year.end_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "End date cannot be after fiscal year's end date")

    update_data = update_period.model_dump(exclude_unset=True)
    update_data["status"] = Status.OPEN.value
    update_data["closed_by"] = None
    update_data["closed_at"] = None
    
    for key, value in update_data.items():
        setattr(period, key, value)

    return repository.update_accounting_periods(db, period)

def close_and_reopen_accounting_period(db: Session, period_id: int):
    period = repository.get_accounting_period_by_id(db, period_id)
    if period is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Accounting Period ID is not found")

    if period.status == Status.OPEN.value:
        period.status = Status.CLOSED.value
        period.closed_by = "System"
        period.closed_at = datetime.now(timezone.utc)
    else:
        period.status = Status.OPEN.value


    return repository.close_and_reopen_accounting_periods(db, period)