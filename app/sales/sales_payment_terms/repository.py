from database.database import get_db
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.sales.sales_payment_terms.models import SalesPaymentTerm, SalesPaymentTermTemplate, SalesPaymentTermTemplateLine

def get_payment_terms(db: Session):
    statement = select(SalesPaymentTerm)
    return db.scalars(statement).all()

def get_payment_term_by_id(db: Session, term_id: int):
    statement = select(SalesPaymentTerm).where(SalesPaymentTerm.id == term_id)
    return db.scalar(statement)

def get_activated_payment_terms(db: Session):
    statement = select(SalesPaymentTerm).where(SalesPaymentTerm.is_active == True)
    return db.scalars(statement).all()

def create_payment_term(db: Session, new_term: SalesPaymentTerm):
    new_data = SalesPaymentTerm(**new_term)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_payment_term(db: Session, update_term: SalesPaymentTerm):
    db.commit()
    db.refresh(update_term)
    return update_term

def get_payment_term_templates(db: Session):
    statement = (
        select(SalesPaymentTermTemplate)
        .options(selectinload(SalesPaymentTermTemplate.lines))
    )
    return db.scalars(statement).all()

def get_payment_term_template_by_id(db: Session, template_id: int):
    statement = (
        select(SalesPaymentTermTemplate)
        .options(selectinload(SalesPaymentTermTemplate.lines))
        .where(SalesPaymentTermTemplate.id == template_id)
    )
    return db.scalar(statement)

def get_activated_payment_term_templates(db: Session):
    statement = (
        select(SalesPaymentTermTemplate)
        .options(selectinload(SalesPaymentTermTemplate.lines))
        .where(SalesPaymentTermTemplate.is_active == True)
    )
    return db.scalars(statement).all()

def create_payment_term_template(db: Session, new_template: SalesPaymentTermTemplate, lines_data: list[dict]):
    new_data = SalesPaymentTermTemplate(**new_template)
    for line in lines_data:
        new_data.lines.append(SalesPaymentTermTemplateLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_payment_term_template(db: Session, update_template: SalesPaymentTermTemplate, lines_data: list[dict]):
    if lines_data is not None:
        update_template.lines.clear()
        db.flush()
        for line in lines_data:
            update_template.lines.append(SalesPaymentTermTemplateLine(**line))
        db.commit()
        db.refresh(update_template)
        return update_template

def activate_payment_term(db: Session, activation: SalesPaymentTermTemplate):
    db.commit()
    db.refresh(activation)
    return activation

def activate_payment_term_template(db: Session, activation: SalesPaymentTermTemplate):
    db.commit()
    db.refresh(activation)
    return activation