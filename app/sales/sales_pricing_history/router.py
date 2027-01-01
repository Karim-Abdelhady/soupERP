from fastapi import APIRouter, Depends
from typing import List
from app.sales.sales_pricing_history.schemas import CIPUpdate, CIPCreate, CIPResponse, Activation
from sqlalchemy.orm import Session
from database.database import get_db
from app.sales.sales_pricing_history import service

router = APIRouter()

@router.get("/customeritemprices/", response_model = List[CIPResponse], tags = ["Customer Item Prices"])
def get_customer_item_prices(db: Session = Depends(get_db)):
    return service.get_activated_item_prices(db)

@router.get("/customeritemprices/activated/", response_model = List[CIPResponse], tags = ["Customer Item Prices"])
def get_activated_customer_item_prices(db: Session = Depends(get_db)):
    return service.get_activated_item_prices(db)

@router.get("/customeritemprices/{price_id}/", response_model = CIPResponse, tags = ["Customer Item Prices"])
def get_customer_item_price_by_id(price_id: int, db: Session = Depends(get_db)):
    return service.get_customer_item_price_by_id(db, price_id)

@router.get("/customers/{customer_id}/customeritemprices/", response_model = List[CIPResponse], tags = ["Customer Item Prices"])
def get_customer_item_prices_by_customer_id(customer_id: int, db: Session = Depends(get_db)):
    return service.get_customer_item_prices_by_customer_id(db, customer_id)

@router.get("/items/{item_id}/customeritemprices/", response_model = List[CIPResponse], tags = ["Customer Item Prices"])
def get_customer_item_prices_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_customer_item_prices_by_item_id(db, item_id)

@router.post("/customeritemprices/", response_model = CIPResponse, tags = ["Customer Item Prices"])
def create_customer_item_price(new_price: CIPCreate, db: Session = Depends(get_db)):
    return service.create_customer_item_price(db, new_price)

@router.patch("/customeritemprices/{price_id}/", response_model = CIPResponse, tags = ["Customer Item Prices"])
def update_customer_item_price(price_id: int, update_price: CIPUpdate, db: Session = Depends(get_db)):
    return service.update_customer_item_price(db, price_id, update_price)

@router.patch("/customeritemprices/{price_id}/activate/", response_model = CIPResponse, tags = ["Customer Item Prices"])
def activate_customer_item_price(price_id: int, activation: Activation, db: Session = Depends(get_db)):
    return service.activate_customer_item_price(db, price_id, activation)