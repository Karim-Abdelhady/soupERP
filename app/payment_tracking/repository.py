from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.payment_tracking.models import PaymentEntry, PaymentAllocation
from app.payment_tracking.enums import InvoiceType

def get_payment_entries(db: Session):
    statement = select(PaymentEntry)
    return db.scalars(statement).all()

def get_payment_entry_by_id(db: Session, entry_id: int):
    statement = (
        select(PaymentEntry)
        .where(PaymentEntry.id == entry_id)
    )
    return db.scalar(statement)

def get_payment_entry_by_payment_number(db: Session, payment_number: str):
    statement = (
        select(PaymentEntry)
        .where(PaymentEntry.payment_number == payment_number)
    )
    return db.scalar(statement)

def get_payment_entries_by_customer_id(db: Session, customer_id: int):
    statement = (
        select(PaymentEntry)
        .where(PaymentEntry.customer_id == customer_id)
    )
    return db.scalars(statement).all()

def get_payment_entries_by_supplier_id(db: Session, supplier_id: int):
    statement = (
        select(PaymentEntry)
        .where(PaymentEntry.supplier_id == supplier_id)
    )
    return db.scalars(statement).all()

def get_payment_allocations(db: Session):
    statement = (
        select(PaymentAllocation)
    )
    return db.scalars(statement)

def get_payment_allocation_by_id(db: Session, allocation_id: int):
    statement = (
        select(PaymentAllocation)
        .where(PaymentAllocation.id == allocation_id)
    )
    return db.scalar(statement)

def get_payment_entry_allocations(db: Session, entry_id: int):
    statement = (
        select(PaymentAllocation)
        .where(PaymentAllocation.payment_entry_id == entry_id)
    )
    return db.scalars(statement).all()

def get_payment_allocations_by_sales_invoice_id(db: Session, invoice_id: int):
    statement = (
        select(PaymentAllocation)
        .where(PaymentAllocation.sales_invoice_id == invoice_id)
    )
    return db.scalars(statement).all()

def get_payment_allocations_by_purchase_invoice_id(db: Session, invoice_id: int):
    statement = (
        select(PaymentAllocation)
        .where(PaymentAllocation.purchase_invoice_id == invoice_id)
    )
    return db.scalars(statement).all()

def get_sales_payment_allocations(db: Session):
    statement = (
        select(PaymentAllocation)
        .where(PaymentAllocation.invoice_type == InvoiceType.SALES_INVOICE.value)
    )
    return db.scalars(statement).all()

def get_purchase_payment_allocations(db: Session):
    statement = (
        select(PaymentAllocation)
        .where(PaymentAllocation.invoice_type == InvoiceType.PURCHASE_INVOICE.value)
    )
    return db.scalars(statement).all()

def create_payment_entry(db: Session, new_entry: PaymentEntry):
    new_data = PaymentEntry(**new_entry)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_payment_entry(db: Session, update_entry: PaymentEntry):
    db.commit()
    db.refresh(update_entry)
    return update_entry

def create_payment_allocation(db: Session, new_allocation: PaymentAllocation):
    new_data = PaymentAllocation(**new_allocation)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_payment_allocation(db: Session, update_allocation: PaymentAllocation):
    db.commit()
    db.refresh(update_allocation)
    return update_allocation