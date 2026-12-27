from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.sales.sales_quotation.models import SalesQuotation, SalesQuotationLine

def get_sales_quotations(db: Session):
    statement = (
        select(SalesQuotation)
        .options(selectinload(SalesQuotation.lines))
    )
    return db.scalars(statement).all()

def get_sales_quotation_by_id(db: Session, quotation_id: int):
    statement = (
        select(SalesQuotation)
        .options(selectinload(SalesQuotation.lines))
        .where(SalesQuotation.id == quotation_id)
    )
    return db.scalar(statement)

def get_sales_quotation_by_line_id(db: Session, line_id: int) -> SalesQuotationLine | None:
    statement = (
        select(SalesQuotationLine)
        .where(SalesQuotationLine.id == line_id)
    )
    return db.scalar(statement)

def get_sales_quotation_by_document_number(db: Session, document_number: str):
    statement = (
        select(SalesQuotation)
        .options(selectinload(SalesQuotation.lines))
        .where(SalesQuotation.document_number == document_number)
    )
    return db.scalar(statement)

def get_sales_quotations_by_customer_id(db: Session, customer_id: int):
    statement = (
        select(SalesQuotation)
        .options(selectinload(SalesQuotation.lines))
        .where(SalesQuotation.customer_id == customer_id)
    )
    return db.scalars(statement).all()

def get_sales_quotations_by_item_id(db: Session, item_id: int):
    statement = (
        select(SalesQuotation)
        .options(selectinload(SalesQuotation.lines))
        .where(SalesQuotationLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_sales_quotations_by_warehouse_id(db: Session, warehouse_id: int):
    statement = (
        select(SalesQuotation)
        .join(SalesQuotation.lines)
        .options(selectinload(SalesQuotation.lines))
        .where(SalesQuotationLine.warehouse_id == warehouse_id)
        .distinct()
    )
    return db.scalars(statement).all()

def create_sales_quotation(db: Session, new_quotation: SalesQuotation, lines_data: list[dict]):
    new_data = SalesQuotation(**new_quotation)
    for line in lines_data:
        new_data.lines.append(SalesQuotationLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_sales_quotation(db: Session, update_quotation: SalesQuotation, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_quotation.lines.clear()
        db.flush()
        for line in lines_data:
            update_quotation.lines.append(SalesQuotationLine(**line))
        db.commit()
        db.refresh(update_quotation)
        return update_quotation