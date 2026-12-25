from fastapi import APIRouter, Depends
from app.sales.customer_settings.territories import service
from typing import List
from app.sales.customer_settings.territories.schemas import TerritoryCreate, TerritoryUpdate, TerritoryResponse, Activation
from database.database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

@router.get("/territories/", response_model = List[TerritoryResponse], tags = ["Territories"])
def get_territories(db: Session = Depends(get_db)):
    return service.get_territories(db)

@router.get("/territories/{territory_id}", response_model = TerritoryResponse, tags = ["Territories"])
def get_territory_by_id(territory_id: int, db: Session = Depends(get_db)):
    return service.get_territory_by_id(db, territory_id)

@router.get("/territories/activated/", response_model= List[TerritoryResponse], tags = ["Territories"])
def get_activated_territories(db: Session = Depends(get_db)):
    return service.get_activated_territories(db)

@router.post("/territories/", response_model = TerritoryResponse, tags = ["Territories"])
def create_territory(new_territory: TerritoryCreate, db: Session = Depends(get_db)):
    return service.create_territory(db, new_territory)

@router.patch("/territories/{territory_id}", response_model = TerritoryResponse, tags = ["Territories"])
def update_territory(territory_id: int, update_territory: TerritoryUpdate, db: Session = Depends(get_db)):
    return service.update_territory(db, territory_id, update_territory)

@router.patch("/territories/{territory_id}/active", response_model= TerritoryResponse, tags = ["Territories"])
def activate_territory(territory_id: int, activate: Activation, db: Session = Depends(get_db)):
    return service.activate_territory(db, territory_id, activate)