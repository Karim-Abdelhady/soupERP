from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from app.sales.returns.credit_note.enums import Status
from typing import List

class LineResponse(BaseModel):
    id: int
    credit_note_id: int
    sales_invoice_line_id: int
    item_id: int | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_rate: Decimal | None = None
    tax_amount: Decimal
    line_total: Decimal

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    sales_invoice_id: int
    sales_return_id: int | None = None
    credit_date: datetime
    reason: str
    currency_id: int | None = None
    subtotal_amount: Decimal
    total_tax_amount: Decimal
    grand_total: Decimal
    status: Status

    lines: List[LineResponse]

class LineCreate(BaseModel):
    sales_invoice_line_id: int
    item_id: int | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_rate: Decimal | None = None

class HeaderCreate(BaseModel):
    document_number: str
    sales_invoice_id: int
    sales_return_id: int | None = None
    credit_date: datetime
    reason: str
    currency_id: int | None = None

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    sales_invoice_line_id: int | None = None
    item_id: int | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_rate: Decimal | None = None

class HeaderUpdate(BaseModel):
    sales_invoice_id: int | None = None
    sales_return_id: int | None = None
    credit_date: datetime | None = None
    reason: str | None = None
    currency_id: int | None = None

    lines: List[LineUpdate] | None = None