from app.sales.delivery_note.models import DeliveryNote, DeliveryNoteLine
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

def get_delivery_notes(db: Session):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
    )
    return db.scalars(statement).all()

def get_delivery_note_by_id(db: Session, note_id: int):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNote.id == note_id)        
    )
    return db.scalar(statement)

def get_delivery_note_by_document_number(db: Session, document_number: str):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNote.document_number == document_number)
    )
    return db.scalar(statement)

def get_delivery_note_line_by_id(db: Session, line_id: int) -> DeliveryNoteLine:
    statement = (
        select(DeliveryNoteLine)
        .where(DeliveryNoteLine.id == line_id)
    )
    return db.scalar(statement)

def get_delivery_notes_by_customer_id(db: Session, customer_id: int):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNote.customer_id == customer_id)
    )
    return db.scalars(statement).all()

def get_delivery_notes_by_sales_order_id(db: Session, order_id: int):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNote.sales_order_id == order_id)
    )
    return db.scalars(statement).all()

def get_delivery_notes_by_item_id(db: Session, item_id: int):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNoteLine.item_id == item_id)
    )
    return db.scalars(statement).all()

def get_delivery_notes_by_warehouse_id(db: Session, warehouse_id: int):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNoteLine.warehouse_id == warehouse_id)
    )
    return db.scalars(statement).all()

def get_delivery_notes_by_batch_id(db: Session, batch_id: int):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNoteLine.batch_id == batch_id)
    )
    return db.scalars(statement).all()

def get_delivery_notes_by_serial_id(db: Session, serial_id: int):
    statement = (
        select(DeliveryNote)
        .options(selectinload(DeliveryNote.lines))
        .where(DeliveryNoteLine.serial_id == serial_id)
    )
    return db.scalars(statement).all()

def create_delivery_note(db: Session, new_note: DeliveryNote, lines_data: list[dict]):
    new_data = DeliveryNote(**new_note)
    for line in lines_data:
        new_data.lines.append(DeliveryNoteLine(**line))
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_delivery_note(db: Session, update_note: DeliveryNote, lines_data: list[dict] | None = None):
    if lines_data is not None:
        update_note.lines.clear()
        db.flush()
        for line in lines_data:
            update_note.lines.append(DeliveryNoteLine(**line))
        db.commit()
        db.refresh(update_note)
        return update_note