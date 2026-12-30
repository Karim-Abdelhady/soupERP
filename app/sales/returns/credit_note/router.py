from fastapi import Depends, APIRouter
from typing import List
from app.sales.returns.credit_note.schemas import HeaderUpdate, HeaderCreate, HeaderResponse
from app.sales.returns.credit_note import service
from sqlalchemy.orm import Session
from database.database import get_db

router = APIRouter()

@router.get("/creditnotes/", response_model = List[HeaderResponse], tags = ["Credit Notes"])
def get_credit_notes(db: Session = Depends(get_db)):
    return service.get_credit_notes(db)

@router.get("/creditnotes/{note_id}/", response_model = HeaderResponse, tags = ["Credit Notes"])
def get_credit_note_by_id(note_id: int, db: Session = Depends(get_db)):
    return service.get_credit_note_by_id(db, note_id)

@router.get("/creditnotes/salesinvoices/{invoice_id}/", response_model = List[HeaderResponse], tags = ["Credit Notes"])
def get_credit_notes_by_sales_invoice_id(invoice_id: int, db: Session = Depends(get_db)):
    return service.get_credit_notes_by_sales_invoice_id(db, invoice_id)

@router.get("/creditnotes/salesreturns/{return_id}/", response_model = List[HeaderResponse], tags = ["Credit Notes"])
def get_credit_notes_by_sales_return_id(return_id: int, db: Session = Depends(get_db)):
    return service.get_credit_notes_by_sales_return_id(db, return_id)

@router.get("/creditnotes/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Credit Notes"])
def get_credit_notes_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_credit_notes_by_item_id(db, item_id)

@router.post("/creditnotes/", response_model = HeaderResponse, tags = ["Credit Notes"])
def create_credit_note(new_note: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_credit_note(db, new_note)

@router.post("/creditnotes/{note_id}/submit/", response_model = HeaderResponse, tags = ["Credit Notes"])
def submit_credit_note(note_id: int, db: Session = Depends(get_db)):
    return service.submit_credit_note(db, note_id)

@router.post("/creditnotes/{note_id}/cancel/", response_model = HeaderResponse, tags = ["Credit Notes"])
def cancel_credit_note(note_id: int, db: Session = Depends(get_db)):
    return service.cancel_credit_note(db, note_id)

@router.patch("/creditnotes/draft/{note_id}/", response_model = HeaderResponse, tags = ["Credit Notes"])
def update_credit_note(note_id: int, update_note: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_credit_note(db, note_id, update_note)