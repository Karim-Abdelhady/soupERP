from fastapi import Depends, APIRouter
from app.accounting.foundations.fiscal_year.schemas import YearResponse, YearUpdate, YearCreate
from app.accounting.foundations.fiscal_year import service
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List

router = APIRouter()

@router.get("/fiscalyears/", response_model = List[YearResponse], tags = ["Fiscal Year"])
def get_fiscal_years(db: Session = Depends(get_db)):
    return service.get_fiscal_years(db)

@router.get("/fiscalyears/{year_id}", response_model = YearResponse, tags = ["Fiscal Year"])
def get_fiscal_year_by_id(year_id: int, db: Session = Depends(get_db)):
    return service.get_fiscal_year_by_id(db, year_id)

@router.get("/companies/{company_id}/fiscalyears/", response_model = YearResponse, tags = ["Fiscal Year"])
def get_current_fiscal_year_for_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_current_fiscal_year_for_company_id(db, company_id)

@router.get("/fiscalyears/opened/", response_model = List[YearResponse], tags = ["Fiscal Year"])
def get_open_fiscal_years(db: Session = Depends(get_db)):
    return service.get_open_fiscal_years(db)

@router.get("/fiscalyears/closed/", response_model = List[YearResponse], tags = ["Fiscal Year"])
def get_closed_fiscal_years(db: Session = Depends(get_db)):
    return service.get_closed_fiscal_years(db)

@router.get("/fiscalyears/activated/", response_model = List[YearResponse], tags = ["Fiscal Year"])
def get_activated_fiscal_years(db: Session = Depends(get_db)):
    return service.get_activated_fiscal_years(db)

@router.get("/fiscalyears/deactivated/", response_model = List[YearResponse], tags = ["Fiscal Year"])
def get_deactivated_fiscal_years(db: Session = Depends(get_db)):
    return service.get_deactivated_fiscal_years(db)

@router.post("/fiscalyears/", response_model = YearResponse, tags = ["Fiscal Year"])
def create_fiscal_year(new_year: YearCreate, db: Session = Depends(get_db)):
    return service.create_fiscal_year(db, new_year)

@router.patch("/fiscalyears/{year_id}", response_model = YearResponse, tags = ["Fiscal Year"])
def update_fiscal_year(year_id: int, update_year: YearUpdate, db: Session = Depends(get_db)):
    return service.update_fiscal_year(db, year_id, update_year)

@router.post("/fiscalyears/{year_id}/reactivate/", response_model = YearResponse, tags = ["Fiscal Year"])
def reactivate_fiscal_year(year_id: int, db: Session = Depends(get_db)):
    return service.reactivate_fiscal_year(db, year_id)

@router.post("/fiscalyears/{year_id}/reopen/", response_model = YearResponse, tags = ["Fiscal Year"])
def close_or_reopen_fiscal_year(year_id: int, db: Session = Depends(get_db)):
    return service.close_or_reopen_fiscal_year(db, year_id)