from fastapi import APIRouter, Depends
from app.accounting.foundations.company_account_settings.schemas import SettingCreate, SettingUpdate, SettingResponse
from typing import List
from sqlalchemy.orm import Session
from database.database import get_db
from app.accounting.foundations.company_account_settings import service

router = APIRouter()

@router.get("/settings/", response_model = List[SettingResponse], tags = ["Company Account Settings"])
def get_settings(db: Session = Depends(get_db)):
    return service.get_settings(db)

@router.get("/settings/{setting_id}", response_model = SettingResponse, tags = ["Company Account Settings"])
def get_setting_by_id(setting_id: int, db: Session = Depends(get_db)):
    return service.get_setting_by_id(db, setting_id)

@router.post("/settings/", response_model = SettingResponse, tags = ["Company Account Settings"])
def create_setting(new_setting: SettingCreate, db: Session = Depends(get_db)):
    return service.create_setting(db, new_setting)

@router.patch("/companies/{company_id}/settings/", response_model = SettingResponse, tags = ["Company Account Settings"])
def update_setting(company_id: int, update_setting: SettingUpdate, db: Session = Depends(get_db)):
    return service.update_setting(db, company_id, update_setting)