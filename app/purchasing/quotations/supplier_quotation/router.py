from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.purchasing.quotations.supplier_quotation import service
from app.purchasing.quotations.supplier_quotation.schemas import HeaderCreate, HeaderUpdate, HeaderResponse
from typing import List
from database.database import get_db

router = APIRouter()

@router.get("/supplierquotations/", response_model = List[HeaderResponse], tags = ["Supplier Quotations"])
def get_supplier_quotation(db: Session = Depends(get_db)):
    return service.get_supplier_quotations(db)

@router.get("/supplierquotations/{quotation_id}", response_model = HeaderResponse, tags = ["Supplier Quotations"])
def get_supplier_quotation_by_id(quotation_id: int, db: Session = Depends(get_db)):
    return service.get_supplier_quotation_by_id(db, quotation_id)

@router.post("/supplierquotations/draft", response_model = HeaderResponse, tags = ["Supplier Quotations"])
def create_supplier_quotation(new_quotation: HeaderCreate, db: Session = Depends(get_db)):
    return service.create_supplier_quotation(db, new_quotation)

@router.post("/supplierquotations/submit/{quotation_id}/", response_model = HeaderResponse, tags = ["Supplier Quotations"])
def submit_supplier_quotation(quotation_id: int, db: Session = Depends(get_db)):
    return service.submit_supplier_quotation(db, quotation_id)

@router.post("/supplierquotations/cancel/{quotation_id}/", response_model = HeaderResponse, tags = ["Supplier Quotations"])
def cancel_supplier_quotation(quotation_id: int, db: Session = Depends(get_db)):
    return service.cancel_supplier_quotation(db, quotation_id)

@router.patch("/supplierquotations/draft/{quotation_id}", response_model = HeaderResponse, tags = ["Supplier Quotations"])
def update_supplier_quotation(quotation_id: int, update_quotation: HeaderUpdate, db: Session = Depends(get_db)):
    return service.update_supplier_quotation(db, quotation_id, update_quotation)