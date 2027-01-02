from fastapi import Depends, APIRouter
from app.accounting.foundations.accounting_periods import service
from app.accounting.foundations.accounting_periods.schemas import PeriodCreate, PeriodUpdate, PeriodResponse
from typing import List
from sqlalchemy.orm import Session
from database.database import get_db

router = APIRouter()

@router.get("/accountingperiods/", response_model = List[PeriodResponse], tags = ["Accounting Period"])
def get_accounting_periods(db: Session = Depends(get_db)):
    return service.get_accounting_periods(db)

@router.get("/accountingperiods/opened/", response_model = List[PeriodResponse], tags = ["Accounting Period"])
def get_open_accounting_periods(db: Session = Depends(get_db)):
    return service.get_open_accounting_periods(db)

@router.get("/accountingperiods/closed/", response_model = List[PeriodResponse], tags = ["Accounting Period"])
def get_closed_accounting_periods(db: Session = Depends(get_db)):
    return service.get_closed_accounting_periods(db)

@router.get("/accountingperiods/{period_id}/", response_model = PeriodResponse, tags = ["Accounting Period"])
def get_accounting_period_by_id(period_id: int, db: Session = Depends(get_db)):
    return service.get_accounting_period_by_id(db, period_id)

@router.get("/companies/{company_id}/accountingperiods/", response_model = List[PeriodResponse], tags = ["Accounting Period"])
def get_accounting_periods_for_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_accounting_periods_for_company_id(db, company_id)

@router.get("/companies/{company_id}/accountingperiods/open/", response_model = List[PeriodResponse], tags = ["Accounting Period"])
def get_open_accounting_periods_for_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_open_accounting_periods_for_company_id(db, company_id)

@router.get("/companies/{company_id}/accountingperiods/closed/", response_model = List[PeriodResponse], tags = ["Accounting Period"])
def get_closed_accounting_periods_for_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_closed_accounting_periods_for_company_id(db, company_id)

@router.get("/fiscalyears/{year_id}/accountingperiods/", response_model = List[PeriodResponse], tags = ["Accounting Period"])
def get_accounting_periods_for_fiscal_year_id(year_id: int, db: Session = Depends(get_db)):
    return service.get_accounting_periods_for_fiscal_year_id(db, year_id)

@router.post("/accountingperiods/", response_model = PeriodResponse, tags = ["Accounting Period"])
def create_accounting_period(new_period: PeriodCreate, db: Session = Depends(get_db)):
    return service.create_accounting_period(db, new_period)

@router.patch("/accountingperiods/{period_id}/", response_model = PeriodResponse, tags = ["Accounting Period"])
def update_accounting_period(period_id: int, update_period: PeriodUpdate, db: Session = Depends(get_db)):
    return service.update_accounting_period(db, period_id, update_period)

@router.post("/accountingperiods/{period_id}/reopen/", response_model = PeriodResponse, tags = ["Accounting Period"])
def close_and_reopen_accounting_period(period_id: int, db: Session = Depends(get_db)):
    return service.close_and_reopen_accounting_period(db, period_id)