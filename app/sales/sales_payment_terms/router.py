from fastapi import Depends, APIRouter
from database.database import get_db
from app.sales.sales_payment_terms import service
from app.sales.sales_payment_terms.schemas import TemplateHeaderCreate, TemplateHeaderUpdate, TemplateHeaderResponse, PaymentTermCreate, PaymentTermResponse, PaymentTermUpdate, ActivatePaymentTerm, ActivatePaymentTermTemplate
from typing import List
from sqlalchemy.orm import Session
router = APIRouter()

@router.get("/salespaymentterms/", response_model=List[PaymentTermResponse], tags = ["Sales Payment Terms"])
def get_payment_terms(db: Session = Depends(get_db)):
    return service.get_payment_terms(db)

@router.get("/salespaymentterms/{term_id}", response_model = PaymentTermResponse, tags = ["Sales Payment Terms"])
def get_payment_term_by_id(term_id: int, db: Session = Depends(get_db)):
    return service.get_payment_term_by_id(db, term_id)

@router.get("/salespaymentterms/activated/", response_model=List[PaymentTermResponse], tags = ["Sales Payment Terms"])
def get_activated_payment_terms(db: Session = Depends(get_db)):
    return service.get_activated_payment_terms(db)

@router.get("/salespaymentterms/templates/", response_model = List[TemplateHeaderResponse], tags = ["Sales Payment Terms"])
def get_payment_term_templates(db: Session = Depends(get_db)):
    return service.get_payment_term_templates(db)

@router.get("/salespaymentterms/templates/{template_id}", response_model = TemplateHeaderResponse, tags = ["Sales Payment Terms"])
def get_payment_term_template_by_id(template_id: int, db: Session = Depends(get_db)):
    return service.get_payment_term_template_by_id(db, template_id)

@router.get("/salespaymentterms/templates/activated/", response_model = List[TemplateHeaderResponse], tags = ["Sales Payment Terms"])
def get_activated_payment_term_templates(db: Session = Depends(get_db)):
    return service.get_activated_payment_term_templates(db)

@router.post("/salespaymentterms/", response_model = PaymentTermResponse, tags = ["Sales Payment Terms"])
def create_payment_term(new_term: PaymentTermCreate, db: Session = Depends(get_db)):
    return service.create_payment_term(db, new_term)

@router.patch("/salespaymentterms/{term_id}", response_model = PaymentTermResponse, tags = ["Sales Payment Terms"])
def update_payment_term(term_id: int, update_template: PaymentTermUpdate, db: Session = Depends(get_db)):
    return service.update_payment_term(db, term_id, update_template)

@router.post("/salespaymentterms/templates/", response_model = TemplateHeaderResponse, tags = ["Sales Payment Terms"])
def create_payment_term_template(new_template: TemplateHeaderCreate, db: Session = Depends(get_db)):
    return service.create_payment_term_template(db, new_template)

@router.patch("/salespaymentterms/templates/{template_id}", response_model = TemplateHeaderResponse, tags = ["Sales Payment Terms"])
def update_payment_term_template(template_id: int, update_template: TemplateHeaderUpdate, db: Session = Depends(get_db)):
    return service.update_payment_term_template(db, template_id, update_template)

@router.patch("/salespaymentterms/{term_id}/activate", response_model = ActivatePaymentTerm, tags = ["Sales Payment Terms"])
def activate_payment_term(term_id: int, activate: ActivatePaymentTerm ,db: Session = Depends(get_db)):
    return service.activate_payment_term(db, term_id, activate)

@router.patch("/salespaymentterms/template/{template_id}/activate", response_model = ActivatePaymentTermTemplate, tags = ["Sales Payment Terms"])
def activate_payment_term_template(template_id: int, activate: ActivatePaymentTermTemplate, db: Session = Depends(get_db)):
    return service.activate_payment_term_template(db, template_id, activate)