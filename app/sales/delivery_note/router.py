from app.sales.delivery_note import service
from fastapi import Depends, APIRouter
from typing import List
from app.sales.delivery_note.schemas import HeaderUpdate, HeaderCreate, HeaderResponse, RejectQuantity
from sqlalchemy.orm import Session
from database.database import get_db
from app.sales.sales_invoices.schemas import HeaderResponse as siHeaderResponse

router = APIRouter()

@router.get("/deliverynotes/", response_model = List[HeaderResponse], tags = ["Delivery Notes"])
def get_delivery_notes(db: Session = Depends(get_db)):
    return service.get_delivery_notes(db)

@router.get("/deliverynotes/{note_id}", response_model = HeaderResponse, tags = ["Delivery Notes"])
def get_delivery_note_by_id(note_id: int, db: Session = Depends(get_db)):
    return service.get_delivery_note_by_id(db, note_id)

@router.get("/deliverynotes/customers/{customer_id}/", response_model = List[HeaderResponse], tags = ["Delivery Notes"])
def get_delivery_notes_by_customer_id(customer_id: int, db: Session = Depends(get_db)):
    return service.get_delivery_notes_by_customer_id(db, customer_id)

@router.get("/deliverynotes/salesorders/{order_id}/", response_model = List[HeaderResponse], tags = ["Delivery Notes"])
def get_delivery_notes_by_sales_order_id(order_id: int, db: Session = Depends(get_db)):
    return service.get_delivery_notes_by_sales_order_id(db, order_id)

@router.get("/deliverynotes/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Delivery Notes"])
def get_delivery_notes_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_delivery_notes_by_item_id(db, item_id)

@router.get("/deliverynotes/warehouses/{warehouse_id}/", response_model = List[HeaderResponse], tags = ["Delivery Notes"])
def get_delivery_notes_by_warehouse_id(warehouse_id: int, db: Session = Depends(get_db)):
    return service.get_delivery_notes_by_warehouse_id(db, warehouse_id)

@router.get("/deliverynotes/itembatches/{batch_id}/", response_model = List[HeaderResponse], tags = ["Delivery Notes"])
def get_delivery_notes_by_batch_id(batch_id: int, db: Session = Depends(get_db)):
    return service.get_delivery_notes_by_batch_id(db, batch_id)

@router.get("/deliverynotes/serialnumbers/{serial_id}/", response_model = List[HeaderResponse], tags = ["Delivery Notes"])
def get_delivery_notes_by_serial_id(serial_id: int, db: Session = Depends(get_db)):
    return service.get_delivery_notes_by_serial_id(db, serial_id)

@router.post("/deliverynotes/", response_model = HeaderResponse, tags = ["Delivery Notes"])
def create_delivery_note(new_note: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_delivery_note(db, new_note)

@router.post("/deliverynotes/{note_id}/submit/", response_model = HeaderResponse, tags = ["Delivery Notes"])
def submit_delivery_note(note_id: int, db: Session = Depends(get_db)):
    return service.submit_delivery_note(db, note_id)

@router.post("/deliverynotes/{note_id}/cancel/", response_model = HeaderResponse, tags = ["Delivery Notes"])
def cancel_delivery_note(note_id: int, db: Session = Depends(get_db)):
    return service.cancel_delivery_note(db, note_id)

@router.patch("/deliverynotes/draft/{note_id}/", response_model = HeaderResponse, tags = ["Delivery Notes"])
def update_delivery_note(note_id: int, update_note: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_delivery_note(db, note_id, update_note)

@router.patch("/deliverynotes/reject/{note_id}/", response_model= HeaderResponse, tags = ["Delivery Notes"])
def reject_delivery_note_quantity(note_id: int, reject_qty: RejectQuantity, db: Session = Depends(get_db)):
    return service.reject_delivery_note_quantity(db, note_id, reject_qty)

@router.post("/deliverynotes/{note_id}/salesinvoices/darft", response_model = siHeaderResponse, tags = ["Delivery Notes"])
def create_sales_invoice_from_delivery_note(order_id: int, db: Session = Depends(get_db)):
    return service.create_sales_invoice_from_delivery_note(db, order_id)