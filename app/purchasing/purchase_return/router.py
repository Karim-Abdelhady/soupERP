from fastapi import APIRouter, Depends
from app.purchasing.purchase_return import service
from sqlalchemy.orm import Session
from app.purchasing.purchase_return.schemas import HeaderUpdate, HeaderCreate, HeaderResponse
from database.database import get_db
from typing import List

router = APIRouter()

@router.get("/purchasereturns/", response_model = List[HeaderResponse], tags = ["Purchase Return"])
def get_purchase_returns(db: Session = Depends(get_db)):
    return service.get_purchase_returns(db)

@router.get("/purchasereturns/{return_id}", response_model = HeaderResponse, tags = ["Purchase Return"])
def get_purchase_return_by_id(return_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_return_by_id(db, return_id)

@router.get("/purchasereturns/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Purchase Return"])
def get_purchase_return_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_returns_by_item_id(db, item_id)

@router.get("/purchasereturns/warehouses/{warehouse_id}", response_model = List[HeaderResponse], tags = ["Purchase Return"])
def get_purchase_return_by_warehouse_id(warehouse_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_returns_by_warehouse_id(db, warehouse_id)

@router.get("/purchasereturns/purchasereceipts/{receipt_id}", response_model=List[HeaderResponse], tags = ["Purchase Return"])
def get_purchase_returns_by_receipt_id(receipt_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_returns_by_receipt_id(db, receipt_id)

@router.get("/purchasereturns/purchaseinvoices/{invoice_id}", response_model=List[HeaderResponse], tags = ["Purchase Return"])
def get_purchase_returns_by_invoice_id(invoice_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_returns_by_invoice_id(db, invoice_id)

@router.post("/purchasereturns/", response_model= HeaderResponse, tags = ["Purchase Return"])
def create_purchase_return(new_return: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_purchase_return(db, new_return)

@router.post("/purchasereturns/submit/{return_id}/", response_model = HeaderResponse, tags = ["Purchase Return"])
def submit_purchase_return(return_id: int, db: Session = Depends(get_db)):
    return service.submit_purchase_return(db, return_id)

@router.post("/purchasereturns/cancel/{return_id}", response_model= HeaderResponse, tags = ["Purchase Return"])
def cancel_purchase_return(return_id: int, db: Session = Depends(get_db)):
    return service.cancel_purchase_return(db, return_id)

@router.patch("/patchreturns/draft/{return_id}/", response_model= HeaderResponse, tags = ["Purchase Return"])
def update_purchase_return(return_id: int, update_return: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_purchase_return(db, return_id, update_return)