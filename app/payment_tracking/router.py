from fastapi import APIRouter, Depends
from app.payment_tracking.schemas import EntryCreate, AllocationCreate, EntryUpdate, AllocationUpdate, EntryResponse, AllocationResponse
from typing import List
from sqlalchemy.orm import Session
from database.database import get_db
from app.payment_tracking import service

router = APIRouter()

@router.get("/paymententries/", response_model = List[EntryResponse], tags = ["Payment Entry"])
def get_payment_entries(db: Session = Depends(get_db)):
    return service.get_payment_entries(db)

@router.get("/paymententries/{entry_id}/", response_model = EntryResponse, tags = ["Payment Entry"])
def get_payment_entry_by_id(entry_id: int, db: Session = Depends(get_db)):
    return service.get_payment_entry_by_id(db, entry_id)

@router.get("/paymententries/customers/{customer_id}/", response_model = List[EntryResponse], tags = ["Payment Entry"])
def get_payment_entries_by_customer_id(customer_id: int, db: Session = Depends(get_db)):
    return service.get_payment_entries_by_customer_id(db, customer_id)

@router.get("/paymententries/suppliers/{supplier_id}/", response_model = List[EntryResponse], tags = ["Payment Entry"])
def get_payment_entries_by_supplier_id(supplier_id: int, db: Session = Depends(get_db)):
    return service.get_payment_entries_by_supplier_id(db, supplier_id)

@router.get("/paymententries/{entry_id}/allocations/", response_model = List[AllocationResponse], tags = ["Payment Entry"])
def get_payment_entry_allocations(entry_id: int, db: Session = Depends(get_db)):
    return service.get_payment_entry_allocations(db, entry_id)

@router.get("/paymentallocations/", response_model = List[AllocationResponse], tags = ["Payment Allocation"])
def get_payment_allocations(db: Session = Depends(get_db)):
    return service.get_payment_allocations(db)

@router.get("/paymentallocations/{allocation_id}/", response_model= AllocationResponse, tags = ["Payment Allocation"])
def get_payment_allocation_by_id(allocation_id: int, db: Session = Depends(get_db)):
    return service.get_payment_allocation_by_id(db, allocation_id)

@router.get("/salesinvoices/{invoice_id}/allocations/", response_model = List[AllocationResponse], tags = ["Payment Allocation"])
def get_payment_allocations_by_sales_invoice_id(invoice_id: int, db: Session = Depends(get_db)):
    return service.get_payment_allocations_by_sales_invoice_id(db, invoice_id)

@router.get("/purchaseinvoices/{invoice_id}/allocations/", response_model = List[AllocationResponse], tags = ["Payment Allocation"])
def get_payment_allocations_by_purchase_invoice_id(invoice_id: int, db: Session = Depends(get_db)):
    return service.get_payment_allocations_by_purchase_invoice_id(db, invoice_id)

@router.get("/salesinvoices/allocations/", response_model = List[AllocationResponse], tags = ["Payment Allocation"])
def get_sales_payment_allocations(db: Session = Depends(get_db)):
    return service.get_sales_payment_allocations(db)

@router.get("/purchaseinvoices/allocations/", response_model = List[AllocationResponse], tags = ["Payment Allocation"])
def get_purchase_payment_allocations(db: Session = Depends(get_db)):
    return service.get_purchase_payment_allocations(db)

@router.post("/paymententries/", response_model = EntryResponse, tags = ["Payment Entry"])
def create_payment_entry(new_entry: EntryCreate, db: Session = Depends(get_db)):
    return service.create_payment_entry(db, new_entry)

@router.post("/paymententries/{entry_id}/submit/", response_model = EntryResponse, tags = ["Payment Entry"])
def submit_payment_entry(entry_id: int, db: Session = Depends(get_db)):
    return service.submit_payment_entry(db, entry_id)

@router.post("/paymententries/{entry_id}/cancel/", response_model = EntryResponse, tags = ["Payment Entry"])
def cancel_payment_entry(entry_id: int, db: Session = Depends(get_db)):
    return service.cancel_payment_entry(db, entry_id)

@router.post("/paymentallocations/", response_model = AllocationResponse, tags = ["Payment Allocation"])
def create_payment_allocations(new_allocation: AllocationCreate, db: Session = Depends(get_db)):
    return service.create_payment_allocation(db, new_allocation)

@router.patch("/paymententries/{entry_id}/", response_model = EntryResponse, tags = ["Payment Entry"])
def update_payment_entry(entry_id: int, update_entry: EntryUpdate, db: Session = Depends(get_db)):
    return service.update_payment_entry(db, entry_id, update_entry)

@router.patch("/paymentallocations/{allocation_id}/", response_model = AllocationResponse, tags = ["Payment Allocation"])
def update_payment_allocation(allocation_id: int, update_allocation: AllocationUpdate, db: Session = Depends(get_db)):
    return service.update_payment_allocation(db, allocation_id, update_allocation)