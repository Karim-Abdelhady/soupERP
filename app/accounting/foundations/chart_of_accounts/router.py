from fastapi import Depends, APIRouter
from app.accounting.foundations.chart_of_accounts.schemas import AccountCreate, AccountUpdate, AccountResponse
from typing import List
from app.accounting.foundations.chart_of_accounts import service
from sqlalchemy.orm import Session
from database.database import get_db

router = APIRouter()

@router.get("/accounts/", response_model = List[AccountResponse], tags = ["Account"])
def get_accounts(db: Session = Depends(get_db)):
    return service.get_accounts(db)

@router.get("/accounts/debits/", response_model = List[AccountResponse], tags = ["Account"])
def get_debit_accounts(db: Session = Depends(get_db)):
    return service.get_debit_accounts(db)

@router.get("/accounts/credits/", response_model = List[AccountResponse], tags = ["Account"])
def get_credit_accounts(db: Session = Depends(get_db)):
    return service.get_credit_accounts(db)

@router.get("/accounts/{account_id}/", response_model = AccountResponse, tags = ["Account"])
def get_account_by_id(account_id: int, db: Session = Depends(get_db)):
    return service.get_account_by_id(db, account_id)

@router.get("/companies/{company_id}/accounts/", response_model = List[AccountResponse], tags = ["Account"])
def get_accounts_from_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_accounts_from_company_id(db, company_id)

@router.get("/companies/{company_id}/accounts/frozen/", response_model = List[AccountResponse], tags = ["Account"])
def get_frozen_accounts_from_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_frozen_accounts_from_company_id(db, company_id)

@router.get("/companies/{company_id}/accounts/activated/", response_model = List[AccountResponse], tags = ["Account"])
def get_activated_accounts_from_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_activated_accounts_from_company_id(db, company_id)

@router.get("/companies/{company_id}/accounts/deactivated/", response_model = List[AccountResponse], tags = ["Account"])
def get_deactivated_accounts_from_company_id(company_id: int, db: Session = Depends(get_db)):
    return service.get_deactivated_accounts_from_company_id(db, company_id)

@router.post("/accounts/", response_model = AccountResponse, tags = ["Account"])
def create_account(new_account: AccountCreate, db: Session = Depends(get_db)):
    return service.create_account(db, new_account)

@router.patch("/accounts/{account_id}/", response_model = AccountResponse, tags = ["Account"])
def update_account(account_id: int, update_account: AccountUpdate, db: Session = Depends(get_db)):
    return service.update_account(db, account_id, update_account)

@router.post("/accounts/{account_id}/regroup/", response_model = AccountResponse, tags = ["Account"])
def group_account(account_id: int, db: Session = Depends(get_db)):
    return service.group_account(db, account_id)

@router.post("/accounts/{account_id}/activate/", response_model = AccountResponse, tags = ["Account"])
def activate_account(account_id: int, db: Session = Depends(get_db)):
    return service.activate_account(db, account_id)

@router.post("/accounts/{account_id}/freeze/", response_model = AccountResponse, tags = ["Account"])
def freeze_account(account_id: int, db: Session = Depends(get_db)):
    return service.freeze_account(db, account_id)