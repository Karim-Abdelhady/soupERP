from pydantic import BaseModel
from decimal import Decimal
from app.payment_tracking.enums import PartyType, Status, PaymentType, InvoiceType
from datetime import datetime

class EntryResponse(BaseModel):
    id: int
    payment_number: str
    party_type: PartyType
    customer_id: int | None = None
    supplier_id: int | None = None
    payment_type: PaymentType
    payment_date: datetime
    currency_id: int
    amount: Decimal
    unallocated_amount: Decimal
    payment_method: str
    reference_number: str
    status: Status

    class Config:
        from_attributes = True

class EntryCreate(BaseModel):
    payment_number: str
    party_type: PartyType
    customer_id: int | None = None
    supplier_id: int | None = None
    payment_type: PaymentType
    payment_date: datetime
    currency_id: int
    amount: Decimal
    payment_method: str
    reference_number: str

class EntryUpdate(BaseModel):
    payment_number: str | None = None
    party_type: PartyType | None = None
    customer_id: int | None = None
    supplier_id: int | None = None
    payment_type: PaymentType | None = None
    payment_date: datetime | None = None
    currency_id: int | None = None
    amount: Decimal | None = None
    payment_method: str | None = None
    reference_number: str | None = None

class AllocationResponse(BaseModel):
    id: int
    payment_entry_id: int
    invoice_type: InvoiceType
    sales_invoice_id: int | None = None
    purchase_invoice_id: int | None = None
    allocated_amount: Decimal

    class Config:
        from_attributes = True

class AllocationCreate(BaseModel):
    payment_entry_id: int
    invoice_type: InvoiceType
    sales_invoice_id: int | None = None
    purchase_invoice_id: int | None = None
    allocated_amount: Decimal

class AllocationUpdate(BaseModel):
    payment_entry_id: int | None = None
    invoice_type: InvoiceType | None = None
    sales_invoice_id: int | None = None
    purchase_invoice_id: int | None = None
    allocated_amount: Decimal | None = None
