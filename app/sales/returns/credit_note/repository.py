from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.sales.returns.credit_note.models import CreditNote, CreditNoteLine

def get_credit_notes(db: Session):
    statement = (
        select(CreditNote)
        .options(selectinload(CreditNote.lines))
    )
    return db.scalars(statement).all()

def get_credit_note_by_id(db: Session, note_id: int):
    statement = (
        select(CreditNote)
        .options(selectinload(CreditNote.lines))
        .where(CreditNote.id == note_id)
    )
    return db.scalar(statement)

def get_credit_note_by_document_number(db: Session, document_number: str):
    statement = (
        select(CreditNote)
        .options(selectinload(CreditNote.lines))
        .where(CreditNote.document_number == document_number)
    )
    return db.scalar(statement)

def get_credit_notes_by_sales_invoice_id(db: Session, invoice_id: int):
    statement = (
        select(CreditNote)
        .options(selectinload(CreditNote.lines))
        .where(CreditNote.sales_invoice_id == invoice_id)
    )
    return db.scalars(statement).all()

def get_credit_notes_by_sales_return_id(db: Session, return_id: int):
    statement = (
        select(CreditNote)
        .options(selectinload(CreditNote.lines))
        .where(CreditNote.sales_return_id == return_id)
    )
    return db.scalars(statement).all()

def get_credit_notes_by_item_id(db: Session, item_id: int):
    statement = (
        select(CreditNote)
        .options(selectinload(CreditNote.lines))
        .where(CreditNoteLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def create_credit_note(db: Session, new_note: CreditNote, lines_data: list[dict]):
    new_data = CreditNote(**new_note)
    for line in lines_data:
        new_data.lines.append(CreditNoteLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_credit_note(db: Session, update_note: CreditNote, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_note.lines.clear()
        db.flush()
        for line in lines_data:
            update_note.lines.append(CreditNoteLine(**line))
        db.commit()
        db.refresh(update_note)
        return update_note