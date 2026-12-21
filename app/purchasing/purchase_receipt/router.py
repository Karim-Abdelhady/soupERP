from fastapi import APIRouter, Depends
from database.database import get_db
from app.purchasing.purchase_receipt import service
from sqlalchemy.orm import Session
from app.purchasing.purchase_receipt.schemas import HeaderResponse, HeaderCreate, HeaderUpdate
from typing import List

router = APIRouter()

@router.get("/purchasereceipts/", response_model = List[HeaderResponse], tags = ["Purchase Receipts"])
def get_purchase_receipts(db: Session = Depends(get_db)):
    return service.get_purchase_receipts(db)

@router.get("/purchasereceipts/{receipt_id}/", response_model = HeaderResponse, tags = ["Purchase Receipts"])
def get_purchase_receipt_by_id(receipt_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_receipt_by_id(db, receipt_id)

@router.get("/purchasereceipts/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Purchase Receipts"])
def get_purchase_receipts_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_receipts_by_item_id(db, item_id)

@router.get("/purchasereceipts/warehouses/{warehouse_id}/", response_model = HeaderResponse, tags = ["Purchase Receipts"])
def get_purchase_receipts_by_warehouse_id(warehouse_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_receipts_by_warehouse_id(db, warehouse_id)

@router.get("/purchasereceipts/batch/{batch_id}", response_model = HeaderResponse, tags = ["Purchase Receipts"])
def get_purchase_receipt_by_batch_id(batch_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_receipt_by_batch_id(db, batch_id)

@router.get("/purchasereceipts/serials/{serial_id}", response_model=HeaderResponse, tags=["Purchase Receipts"])
def get_purchase_receipt_by_serial_id(serial_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_receipt_by_serial_id(db, serial_id)

@router.post("/purchasereceipts/", response_model = HeaderResponse, tags = ["Purchase Receipts"])
def create_purchase_receipt(new_receipt: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_purchase_receipt(db, new_receipt)

@router.post("/purchasereceipts/submit/{receipt_id}", response_model= HeaderResponse, tags = ["Purchase Receipts"])
def submit_purchase_receipt(receipt_id: int, db: Session = Depends(get_db)):
    return service.submit_purhase_receipt(db, receipt_id)

@router.post("/purchasereceipts/cancel/{receipt_id}", response_model= HeaderResponse, tags = ["Purchase Receipts"])
def cancel_purchase_receipt(receipt_id: int, db: Session = Depends(get_db)):
    return service.cancel_purchase_receipt(db, receipt_id)

@router.patch("/purchasereceipts/draft/{receipt_id}", response_model= HeaderResponse, tags = ["Purchase Receipts"])
def update_purchase_receipt(receipt_id: int, update_receipt: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_purchase_receipt(db, receipt_id, update_receipt)