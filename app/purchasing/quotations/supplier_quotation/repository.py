from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.purchasing.quotations.supplier_quotation.models import SupplierQuotation, SupplierQuotationLine

def get_supplier_quotations(db: Session):
    statement = (
        select(SupplierQuotation)
        .options(selectinload(SupplierQuotation.lines))
    )
    return db.scalars(statement).all()

def get_supplier_quotation_by_id(db: Session, quotation_id: int):
    statement = (
        select(SupplierQuotation)
        .options(selectinload(SupplierQuotation.lines))
        .where(SupplierQuotation.id == quotation_id)
    )
    return db.scalar(statement)

def get_supplier_quotation_by_document_number(db: Session, document_number: str):
    statement = (
        select(SupplierQuotation)
        .options(selectinload(SupplierQuotation.lines))
        .where(SupplierQuotation.document_number == document_number)
    )
    return db.scalar(statement)

def create_supplier_quotation(db: Session, new_quotation: SupplierQuotation, lines_data: list[dict]):
    new_data = SupplierQuotation(**new_quotation)
    for line in lines_data:
        new_data.lines.append(SupplierQuotationLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_supplier_quotation(db: Session, update_quotation: SupplierQuotation, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_quotation.lines.clear()
        db.flush()
        for line in lines_data:
            update_quotation.lines.append(SupplierQuotationLine(**line))
        db.commit()
        db.refresh(update_quotation)
        return update_quotation