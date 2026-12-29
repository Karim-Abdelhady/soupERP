from app.sales.sales_order import service
from fastapi import APIRouter, Depends
from typing import List
from app.sales.sales_order.schemas import HeaderUpdate, HeaderCreate, HeaderResponse
from sqlalchemy.orm import Session
from database.database import get_db
from app.sales.delivery_note.schemas import HeaderResponse as dnHeaderResponse
from app.sales.sales_invoices.schemas import HeaderResponse as siHeaderResponse

router = APIRouter()

@router.get("/salesorders/", response_model = List[HeaderResponse], tags = ["Sales Orders"])
def get_sales_orders(db: Session = Depends(get_db)):
    return service.get_sales_orders(db)

@router.get("/salesorders/{order_id}", response_model = HeaderResponse, tags = ["Sales Orders"])
def get_sales_order_by_id(order_id: int, db: Session = Depends(get_db)):
    return service.get_sales_order_by_id(db, order_id)

@router.get("/salesorders/customers/{customer_id}", response_model = List[HeaderResponse], tags = ["Sales Orders"])
def get_sales_orders_by_customer_id(customer_id: int, db: Session = Depends(get_db)):
    return service.get_sales_orders_by_customer_id(db, customer_id)

@router.get("/salesorders/salesquotations/{quotation_id}", response_model = List[HeaderResponse], tags = ["Sales Orders"])
def get_sales_orders_by_sales_quotation_id(quotation_id: int, db: Session = Depends(get_db)):
    return service.get_sales_orders_by_sales_quotation_id(db, quotation_id)

@router.get("/salesorders/items/{item_id}/", response_model = List[HeaderResponse], tags = ["Sales Orders"])
def get_sales_orders_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_sales_orders_by_item_id(db, item_id)

@router.get("/salesorders/warehouses/{warehouse_id}/", response_model = List[HeaderResponse], tags = ["Sales Orders"])
def get_sales_orders_by_warehouse_id(warehouse_id: int, db: Session = Depends(get_db)):
    return service.get_sales_orders_by_warehouse_id(db, warehouse_id)

@router.post("/salesorders/", response_model = HeaderResponse, tags = ["Sales Orders"])
def create_sales_orders(new_order: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_sales_order(db, new_order)

@router.post("/salesorders/{order_id}/submit/", response_model = HeaderResponse, tags = ["Sales Orders"])
def submit_sales_orders(order_id: int, db: Session = Depends(get_db)):
    return service.submit_sales_order(db, order_id)

@router.post("/salesorders/{order_id}/cancel/", response_model = HeaderResponse, tags = ["Sales Orders"])
def cancel_sales_orders(order_id: int, db: Session = Depends(get_db)):
    return service.cancel_sales_order(db, order_id)

@router.patch("/salesorders/draft/{order_id}/", response_model = HeaderResponse, tags = ["Sales Orders"])
def update_sales_orders(order_id: int, update_order: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_sales_order(db, order_id, update_order)

@router.post("/salesorders/{order_id}/deliverynotes/draft/", response_model = dnHeaderResponse, tags = ["Sales Orders"])
def create_delivery_note_from_order(order_id: int, db: Session = Depends(get_db)):
    return service.create_delivery_note_from_order(db, order_id)

@router.post("/salesorders/{order_id}/salesinvoices/draft/", response_model = siHeaderResponse, tags = ["Sales Orders"])
def create_sales_invoice_from_order(order_id: int, db: Session = Depends(get_db)):
    return service.create_sales_invoice_from_order(db, order_id)