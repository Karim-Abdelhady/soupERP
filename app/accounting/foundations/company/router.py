from fastapi import Depends, APIRouter
from sqlalchemy.orm import Session
from database.database import get_db
from app.accounting.foundations.company.schemas import CompanyUpdate, CompanyCreate, CompanyResponse, ActivateCompany
from app.accounting.foundations.company import service
from typing import List

router = APIRouter()

@router.get("/companies/", response_model = List[CompanyResponse], tags = ["Company"])
def get_companies(db: Session = Depends(get_db)):
    return service.get_companies(db)

@router.get("/companies/code/{company_code}/", response_model = CompanyResponse, tags = ["Company"])
def get_company_by_code(company_code: str, db: Session = Depends(get_db)):
    return service.get_company_by_company_code(db, company_code)

@router.get("/companies/vat/{vat}/", response_model = CompanyResponse, tags = ["Company"])
def get_company_by_vat(vat: str, db: Session = Depends(get_db)):
    return service.get_company_by_vat(db, vat)


@router.get("/companies/id/{company_id}/", response_model = CompanyResponse, tags = ["Company"])
def get_company_by_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_company_by_id(db, company_id)

@router.post("/companies/", response_model = CompanyResponse, tags = ["Company"])
def create_company(new_company: CompanyCreate, db: Session = Depends(get_db)):
    return service.create_company(db, new_company)

@router.patch("/companies/{company_id}/", response_model = CompanyResponse, tags = ["Company"])
def update_company(company_id: int, update_company: CompanyUpdate, db: Session = Depends(get_db)):
    return service.update_company(db, company_id, update_company)

@router.patch("/companies/{company_id}/activate/", response_model = CompanyResponse, tags = ["Company"])
def activate_company(company_id: int, activate: ActivateCompany, db: Session = Depends(get_db)):
    return service.activate_company(db, company_id, activate)