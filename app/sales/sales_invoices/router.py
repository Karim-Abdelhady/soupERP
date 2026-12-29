from fastapi import APIRouter, Depends
from app.sales.sales_invoices.schemas import HeaderCreate, HeaderResponse, HeaderUpdate
from typing import List
from sqlalchemy.orm import Session
from app.sales.sales_invoices import service
from database.database import get_db

router = APIRouter()

@router.get("/salesinvoices", response_model = List[HeaderResponse], tags = ["Sales Invoices"])
def get_sales_invoices(db: Session = Depends(get_db)):
    return service.get_sales_invoices(db)

@router.get("/salesinvoices/{invoice_id}/", response_model = HeaderResponse, tags = ["Sales Invoices"])
def get_sales_invoice_by_id(invoice_id: int, db: Session = Depends(get_db)):
    return service.get_sales_invoice_by_id(db, invoice_id)

@router.get("/salesinvoices/customers/{customer_id}/", response_model = List[HeaderResponse], tags = ["Sales Invoices"])
def get_sales_invoices_by_customer_id(customer_id: int, db: Session = Depends(get_db)):
    return service.get_sales_invoices_by_customer_id(db, customer_id)

@router.get("/salesinvoices/salesorders/{order_id}/", response_model = List[HeaderResponse], tags = ["Sales Invoices"])
def get_sales_invoices_by_sales_order_id(order_id: int, db: Session = Depends(get_db)):
    return service.get_sales_invoices_by_sales_order_id(db, order_id)

@router.get("/salesinvoices/deliverynotes/{note_id}/", response_model = List[HeaderResponse], tags = ["Sales Invoices"])
def get_sales_invoices_by_delivery_note_id(note_id: int, db: Session = Depends(get_db)):
    return service.get_sales_invoices_by_delivery_note_id(db, note_id)

@router.get("/salesinvoices/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Sales Invoices"])
def get_sales_invoices_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_sales_invoices_by_item_id(db, item_id)

@router.post("/salesinvoices/", response_model = HeaderResponse, tags = ["Sales Invoices"])
def create_sales_invoice(new_invoice: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_sales_invoice(db, new_invoice)

@router.post("/salesinvoices/{invoice_id}/submit", response_model = HeaderResponse, tags = ["Sales Invoices"])
def submit_sales_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return service.submit_sales_invoice(db, invoice_id)

@router.post("/salesinvoices/{invoice_id}/cancel/", response_model = HeaderResponse, tags = ["Sales Invoices"])
def cancel_sales_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return service.cancel_sales_invoice(db, invoice_id)

@router.patch("/salesinvoices/{invoice_id}/draft/", response_model = HeaderResponse, tags = ["Sales Invoices"])
def update_sales_invoice(invoice_id: int, update_invoice: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_sales_invoice(db, invoice_id, update_invoice)