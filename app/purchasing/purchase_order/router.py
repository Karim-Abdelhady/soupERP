from fastapi import APIRouter, Depends
from database.database import get_db
from sqlalchemy.orm import Session
from app.purchasing.purchase_order import service
from app.purchasing.purchase_order.schemas import HeaderCreate, HeaderResponse, HeaderUpdate
from typing import List

router = APIRouter()

@router.get("/purchaseorders/", response_model=List[HeaderResponse], tags = ["Purchase Orders"])
def get_purchase_orders(db: Session = Depends(get_db)):
    return service.get_purchase_orders(db)

@router.get("/purchaseorders/{order_id}", response_model=HeaderResponse, tags = ["Purchase Orders"])
def get_purchase_order_by_id(order_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_order_by_id(db, order_id)

@router.get("/purchaseorders/items/{item_id}", response_model=List[HeaderResponse], tags = ["Purchase Orders"])
def get_purchase_orders_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_orders_by_item_id(db, item_id)

@router.get("/purchaseorders/warehouses/{warehouse_id}", response_model=List[HeaderResponse], tags = ["Purchase Orders"])
def get_purchase_orders_by_warehouse_id(warehouse_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_orders_by_warehouse_id(db, warehouse_id)

@router.post("/purchaseorders/draft/", response_model=HeaderResponse, tags = ["Purchase Orders"])
def create_purchase_order(new_order: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_purchase_order(db, new_order)

@router.post("/purchaseorders/submit/{order_id}", response_model=HeaderResponse, tags = ["Purchase Orders"])
def submit_purchase_order(order_id: int, db: Session = Depends(get_db)):
    return service.submit_purchase_order(db, order_id)

@router.post("/purchaseorders/cancel/{order_id}/", response_model = HeaderResponse, tags = ["Purchase Orders"])
def cancel_purchase_order(order_id: int, db: Session = Depends(get_db)):
    return service.cancel_purchase_order(db, order_id)

@router.patch("/purchaseorders/update/{order_id}/", response_model = HeaderResponse, tags = ["Purchase Orders"])
def update_purchase_order(order_id: int, update_order: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_purchase_order(db, order_id, update_order)