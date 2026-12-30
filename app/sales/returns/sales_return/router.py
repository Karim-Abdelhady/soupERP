from fastapi import APIRouter, Depends
from app.sales.returns.sales_return import service
from typing import List
from app.sales.returns.sales_return.schemas import HeaderUpdate, HeaderCreate, HeaderResponse
from sqlalchemy.orm import Session
from database.database import get_db

router = APIRouter()

@router.get("/salesreturns/", response_model = List[HeaderResponse], tags = ["Sales Returns"])
def get_sales_returns(db: Session = Depends(get_db)):
    return service.get_sales_returns(db)

@router.get("/salesreturns/{return_id}/", response_model = HeaderResponse, tags = ["Sales Returns"])
def get_sales_return_by_id(return_id: int, db: Session = Depends(get_db)):
    return service.get_sales_return_by_id(db, return_id)

@router.get("/salesreturns/deliverynotes/{note_id}/", response_model = List[HeaderResponse], tags = ["Sales Returns"])
def get_sales_returns_by_delivery_note_id(note_id: int, db: Session = Depends(get_db)):
    return service.get_sales_returns_by_delivery_note_id(db, note_id)

@router.get("/salesreturns/salesinvoices/{invoice_id}/", response_model = List[HeaderResponse], tags = ["Sales Returns"])
def get_sales_returns_by_sales_invoice_id(invoice_id: int, db: Session = Depends(get_db)):
    return service.get_sales_returns_by_sales_invoice_id(db, invoice_id)

@router.get("/salesreturns/warehouses/{warehouse_id}/", response_model = List[HeaderResponse], tags = ["Sales Returns"])
def get_sales_returns_by_warehouse_id(warehouse_id: int, db: Session = Depends(get_db)):
    return service.get_sales_returns_by_warehouse_id(db, warehouse_id)

@router.get("/salesreturns/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Sales Returns"])
def get_sales_returns_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_sales_returns_by_item_id(db, item_id)

@router.get("/salesreturns/itembatches/{batch_id}/", response_model = List[HeaderResponse], tags = ["Sales Returns"])
def get_sales_returns_by_batch_id(batch_id: int, db: Session = Depends(get_db)):
    return service.get_sales_returns_by_batch_id(db, batch_id)

@router.post("/salesreturns/", response_model = HeaderResponse, tags = ["Sales Returns"])
def create_sales_return(new_return: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_sales_return(db, new_return)

@router.patch("/salesreturns/draft/{return_id}/", response_model = HeaderResponse, tags = ["Sales Returns"])
def update_sales_return(return_id: int, update_return: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_sales_return(db, return_id, update_return)

@router.post("/salesreturns/{return_id}/submit/", response_model = HeaderResponse, tags = ["Sales Returns"])
def submit_sales_return(return_id: int, db: Session = Depends(get_db)):
    return service.submit_sales_return(db, return_id)

@router.post("/salesreturns/{return_id}/cancel/", response_model = HeaderResponse, tags = ["Sales Returns"])
def cancel_sales_return(return_id: int, db: Session = Depends(get_db)):
    return service.cancel_sales_return(db, return_id)