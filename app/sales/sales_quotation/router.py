from fastapi import APIRouter, Depends
from app.sales.sales_quotation import service
from typing import List
from app.sales.sales_quotation.schemas import HeaderUpdate, HeaderCreate, HeaderResponse
from sqlalchemy.orm import Session
from database.database import get_db
from app.sales.sales_order.schemas import HeaderResponse as soHeaderResponse

router = APIRouter()

@router.get("/salesquotations/", response_model = List[HeaderResponse], tags = ["Sales Quotations"])
def get_sales_quotations(db: Session = Depends(get_db)):
    return service.get_sales_quotations(db)

@router.get("/salesquotations/{quotation_id}/", response_model = HeaderResponse, tags = ["Sales Quotations"])
def get_sales_quotation_by_id(quotation_id: int, db: Session = Depends(get_db)):
    return service.get_sales_quotation_by_id(db, quotation_id)

@router.get("/salesquotations/customers/{customer_id}/", response_model = List[HeaderResponse], tags = ["Sales Quotations"])
def get_sales_quotations_by_customer_id(customer_id: int, db: Session = Depends(get_db)):
    return service.get_sales_quotations_by_customer_id(db, customer_id)

@router.get("/salesquotations/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Sales Quotations"])
def get_sales_quotations_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_sales_quotations_by_item_id(db, item_id)

@router.get("/salesquotations/warehouses/{warehouse_id}", response_model = List[HeaderResponse], tags = ["Sales Quotations"])
def get_sales_quotations_by_warehouse_id(warehouse_id: int, db: Session = Depends(get_db)):
    return service.get_sales_quotations_by_warehouse_id(db, warehouse_id)

@router.post("/salesquotations/", response_model = HeaderResponse, tags = ["Sales Quotations"])
def create_sales_quotation(new_quotation: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_sales_quotation(db, new_quotation)

@router.patch("/salesquotations/{quotation_id}", response_model = HeaderResponse, tags = ["Sales Quotations"])
def update_sales_quotation(quotation_id: int, update_quotation: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_sales_quotation(db, quotation_id, update_quotation)

@router.post("/salesquotations/{quotation_id}/submit/", response_model = HeaderResponse, tags = ["Sales Quotations"])
def submit_sales_quotation(quotation_id: int, db: Session = Depends(get_db)):
    return service.submit_sales_quotation(db, quotation_id)

@router.post("/salesquotations/{quotation_id}/cancel/", response_model = HeaderResponse, tags = ["Sales Quotations"])
def cancel_sales_quotation(quotation_id: int, db: Session = Depends(get_db)):
    return service.cancel_sales_quotation(db, quotation_id)

@router.post("/salesquotations/{quotation_id}/accept/", response_model = HeaderResponse, tags = ["Sales Quotations"])
def accept_sales_quotation(quotation_id: int, db: Session = Depends(get_db)):
    return service.accept_sales_quotation(db, quotation_id)

@router.post("/salesquotations/{quotation_id}/reject/", response_model = HeaderResponse, tags = ["Sales Quotations"])
def reject_sales_quotation(quotation_id: int, db: Session = Depends(get_db)):
    return service.reject_sales_quotation(db, quotation_id)

@router.post("/salesquotations/{quotation_id}/salesorders/", response_model = soHeaderResponse, tags = ["Sales Quotations"])
def create_order_from_quotation(quotation_id: int, db: Session = Depends(get_db)):
    return service.create_order_from_quotation(db, quotation_id)