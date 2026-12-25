from fastapi import Depends, APIRouter
from app.sales.customer_settings.customer_groups import service
from app.sales.customer_settings.customer_groups.schemas import GroupCreate, GroupUpdate, GroupResponse, Activation
from typing import List
from database.database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

@router.get("/customergroups/", response_model = List[GroupResponse], tags = ["Customer Groups"])
def get_customer_groups(db: Session = Depends(get_db)):
    return service.get_customer_groups(db)

@router.get("/customergroups/{group_id}", response_model = GroupResponse, tags = ["Customer Groups"])
def get_customer_group_by_id(group_id: int, db: Session = Depends(get_db)):
    return service.get_customer_group_by_id(db, group_id)

@router.get("/customergroups/activated/", response_model = List[GroupResponse], tags = ["Customer Groups"])
def get_activated_customer_groups(db: Session = Depends(get_db)):
    return service.get_activated_customer_groups(db)

@router.post("/customergroups", response_model = GroupResponse, tags = ["Customer Groups"])
def create_customer_group(new_group: GroupCreate, db: Session = Depends(get_db)):
    return service.create_customer_group(db, new_group)

@router.patch("/customergroups/{group_id}", response_model = GroupResponse, tags = ["Customer Groups"])
def update_customer_group(group_id: int, update_group: GroupUpdate, db: Session = Depends(get_db)):
    return service.update_customer_group(db, group_id, update_group)

@router.patch("/customergroups/{group_id}/active", response_model= GroupResponse, tags = ["Customer Groups"])
def activate_customer_group(group_id: int, activate: Activation, db: Session = Depends(get_db)):
    return service.activate_customer_group(db, group_id, activate)