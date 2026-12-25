from fastapi import Depends, APIRouter
from typing import List
from app.sales.price_lists.schemas import ListResponse, PriceResponse, ListCreate, PriceCreate, ListUpdate, PriceUpdate, ActivatePrice, ActivateList
from sqlalchemy.orm import Session
from database.database import get_db
from app.sales.price_lists import service

router = APIRouter()

@router.get("/pricelists", response_model = List[ListResponse], tags = ["Price Lists"])
def get_price_lists(db: Session = Depends(get_db)):
    return service.get_price_lists(db)

@router.get("/pricelists/{list_id}", response_model = ListResponse, tags = ["Price Lists"])
def get_price_list_by_id(list_id: int, db: Session = Depends(get_db)):
    return service.get_price_list_by_id(db, list_id)

@router.get("/pricelists/activated/", response_model = List[ListResponse], tags = ["Price Lists"])
def get_activated_price_lists(db: Session = Depends(get_db)):
    return service.get_activated_price_lists(db)

@router.post("/pricelists/", response_model = ListResponse, tags = ["Price Lists"])
def create_price_list(new_list: ListCreate, db: Session = Depends(get_db)):
    return service.create_price_list(db, new_list)

@router.patch("/pricelists/{list_id}", response_model = ListResponse, tags = ["Price Lists"])
def update_price_list(list_id: int, update_list: ListUpdate, db: Session = Depends(get_db)):
    return service.update_price_list(db, list_id, update_list)

@router.patch("/pricelists/{list_id}/activate/", response_model = ListResponse, tags = ["Price Lists"])
def activate_price_list(list_id: int, activate: ActivateList, db: Session = Depends(get_db)):
    return service.activate_price_list(db, list_id, activate)

@router.get("/itemprices/", response_model = List[PriceResponse], tags = ["Item Prices"])
def get_item_prices(db: Session = Depends(get_db)):
    return service.get_item_prices(db)

@router.get("/itemprices/activated/", response_model = List[PriceResponse], tags = ["Item Prices"])
def get_activated_item_prices(db: Session = Depends(get_db)):
    return service.get_activated_item_prices(db)

@router.get("/itemprices/{price_id}/", response_model = PriceResponse, tags = ["Item Prices"])
def get_item_price_by_id(price_id: int, db: Session = Depends(get_db)):
    return service.get_item_price_by_id(db, price_id)

@router.get("/itemprices/items/{item_id}/", response_model = List[PriceResponse], tags = ["Item Prices"])
def get_item_prices_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_item_prices_by_item_id(db, item_id)

@router.post("/itemprices/", response_model = PriceResponse, tags = ["Item Prices"])
def create_item_price(new_price: PriceCreate, db: Session = Depends(get_db)):
    return service.create_item_price(db, new_price)

@router.patch("/itemprices/{price_id}", response_model = PriceResponse, tags = ["Item Prices"])
def update_item_price(price_id: int, update_price: PriceUpdate, db: Session = Depends(get_db)):
    return service.update_item_price(db, price_id, update_price)

@router.patch("/itemprices/{price_id}/activate", response_model = PriceResponse, tags = ["Item Prices"])
def activate_item_price(price_id: int, activate: ActivatePrice, db: Session = Depends(get_db)):
    return service.activate_item_price(db, price_id, activate)

