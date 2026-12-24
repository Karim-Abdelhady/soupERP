from app.sales.sales_payment_terms.schemas import PaymentTermCreate, PaymentTermUpdate, TemplateHeaderCreate, TemplateHeaderUpdate
from sqlalchemy.orm import Session
from app.sales.sales_payment_terms import repository
from fastapi import HTTPException, status
from decimal import Decimal
from app.sales.sales_payment_terms.models import SalesPaymentTermTemplateLine
from app.sales.sales_payment_terms.schemas import ActivatePaymentTerm, ActivatePaymentTermTemplate

def get_payment_terms(db: Session):
    terms = repository.get_payment_terms(db)
    if not terms:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Sales Payment Terms were found")
    return terms

def get_payment_term_by_id(db: Session, term_id: int):
    term = repository.get_payment_term_by_id(db, term_id)
    if term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Term ID is not found")
    return term

def get_activated_payment_terms(db: Session):
    terms = repository.get_activated_payment_terms(db)
    if not terms:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated sales payment terms were found")
    return terms

def get_payment_term_templates(db: Session):
    templates = repository.get_payment_term_templates(db)
    if not templates:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No sales payment term templates were found")
    return templates

def get_payment_term_template_by_id(db: Session, template_id: int):
    template = repository.get_payment_term_template_by_id(db, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales payment term ID is not found")
    return template

def get_activated_payment_term_templates(db: Session):
    templates = repository.get_activated_payment_term_templates(db)
    if not templates:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated sales payment terms were found")
    return templates

def create_payment_term(db: Session, new_term: PaymentTermCreate):
    if new_term.due_days < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Due days can not be negative")

    new_data = new_term.model_dump(exclude_unset=True)
    new_data["is_active"] = True
    return repository.create_payment_term(db, new_data)

def update_payment_term(db: Session, term_id: int, update_term: PaymentTermUpdate):
    term = repository.get_payment_term_by_id(db, term_id)
    if term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Term ID is not found")

    if term.due_days is not None and term.due_days < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Due days cannot be negative")

    update_data = update_term.model_dump(exclude_unset=True)
    for key,value in update_data.items():
        setattr(term, key, value)

    return repository.update_payment_term(db, term)

def create_payment_term_template(db: Session, new_template: TemplateHeaderCreate):
    if not new_template.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Term Template must at least have one line")

    total = Decimal("0.00")
    prepared_lines: list[dict] = []

    for line in new_template.lines:
        if line.invoice_portion < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invoice Portion cannot be negative")
        term = repository.get_payment_term_by_id(db, line.payment_term_id)
        if term is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Term ID is not found")

        total = total + line.invoice_portion
        prepared_lines.append(
            {
                "payment_term_id": line.payment_term_id,
                "invoice_portion": line.invoice_portion,
                "description": line.description
            }
        )

    if total != Decimal("100.00"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Total must be equal to 100.00 or 100%")

    new_data = {
        "template_name": new_template.template_name,
        "is_active": True
    }
    return repository.create_payment_term_template(db, new_data, prepared_lines)

def update_payment_term_template(db: Session, template_id: int, update_template: TemplateHeaderUpdate):
    template = repository.get_payment_term_template_by_id(db, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Term Template ID is not found")
    if not template.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Term Template ID is inactive")

    update_data = update_template.model_dump(exclude_unset=True)
    lines_data = update_data.pop("lines", None)

    prepared_lines: list[dict] | None = None

    if lines_data is not None:
        if not lines_data:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Term Template must have at least one line")

        total = Decimal("0.00")
        for line in lines_data:
            payment_term_id = lines_data.get("payment_term_id")
            invoice_portion = lines_data.get("invoice_portion")

            if payment_term_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Term ID is requierd for each template")
            if invoice_portion is None or invoice_portion <= Decimal("0.00"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invoice portion must be greater than 0.00")

            payment_term = repository.get_payment_term_by_id(db, payment_term_id)
            if payment_term is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Term ID is not found")
            if not payment_term.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Term ID is inactive")

            total = total + invoice_portion
            prepared_lines.append(
                {
                    "payment_term_id": payment_term_id,
                    "invoice_portion": invoice_portion,
                    "description": lines_data.get("description")
                }
            )

        if total != Decimal("100.00"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invoice portion must sum to excatly 100.00 or 100%")

    for key, value in update_data.items():
        setattr(template, key, value)

    return repository.update_payment_term_template(db, template, lines_data)

def activate_payment_term(db: Session, term_id: int, activate: ActivatePaymentTerm):
    term = repository.get_payment_term_by_id(db, term_id)
    if term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Term ID is not found")

    if activate.is_active is not None:
        term.is_active = activate.is_active

    return repository.activate_payment_term(db, term)

def activate_payment_term_template(db: Session, template_id:int, activate: ActivatePaymentTermTemplate):
    template = repository.get_payment_term_template_by_id(db, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Term Template ID is not found")

    if activate.is_active is not None:
        template.is_active = activate.is_active

    return repository.activate_payment_term_template(db, template)