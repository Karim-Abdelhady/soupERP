from fastapi import APIRouter, Depends
from database.database import get_db
from sqlalchemy.orm import Session
from app.purchasing.purchase_invoice import service
from app.purchasing.purchase_invoice.schemas import HeaderUpdate, HeaderCreate, HeaderResponse
from typing import List

router = APIRouter()

@router.get("/purchaseinvoices/", response_model= List[HeaderResponse], tags = ["Purchase Invoices"])
def get_purchase_invoices(db: Session = Depends(get_db)):
    return service.get_purchase_invoices(db)

@router.get("/purchaseinvoices/{invoice_id}", response_model= HeaderResponse, tags = ["Purchase Invoices"])
def get_purchase_invoice_by_id(invoice_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_invoice_by_id(db, invoice_id)

@router.get("/purchaseinvoices/items/{item_id}", response_model = List[HeaderResponse], tags = ["Purchase Invoices"])
def get_purchase_invoice_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_invoices_by_item_id(db, item_id)

@router.get("/purchaseinvoices/purchasereceipts/{receipt_id}", response_model = List[HeaderResponse], tags = ["Purchase Invoices"])
def get_purchase_invoices_by_purchase_receipt_id(receipt_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_invoices_by_purchase_receipt_id(db, receipt_id)

@router.get("/purchaseinvoices/purchaseorders/{order_id}", response_model=List[HeaderResponse], tags = ["Purchase Invoices"])
def get_purchase_invoices_by_purchase_order_id(order_id: int, db: Session = Depends(get_db)):
    return service.get_purchase_invoices_by_purchase_order_id(db, order_id)

@router.post("/purchaseinvoices/draft/", response_model=HeaderResponse, tags = ["Purchase Invoices"])
def create_purchase_invoice(new_invoice: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_purchase_invoice(db, new_invoice)

@router.post("/purchaseinvoices/submit/{invoice_id}/", response_model = HeaderResponse, tags = ["Purchase Invoices"])
def submit_purchase_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return service.submit_purchase_invoice(db, invoice_id)

@router.post("/purchaseinvoices/cancel/{invoice_id}/", response_model=HeaderResponse, tags = ["Purchase Invoices"])
def cancel_purchase_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return service.cancel_purchase_invoice(db, invoice_id)

@router.patch("/purchaseinvoices/draft/{invoice_id}/", response_model = HeaderResponse, tags = ["Purchase Invoices"])
def update_purchase_invoice(invoice_id: int, update_invoice: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_purchase_invoice(db, invoice_id, update_invoice)