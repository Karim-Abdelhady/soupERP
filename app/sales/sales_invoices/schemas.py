from pydantic import BaseModel
from datetime import datetime
from app.sales.sales_invoices.enums import Status
from decimal import Decimal
from typing import List

class LineResponse(BaseModel):
    id: int
    sales_invoice_id: int
    sales_order_line_id: int | None = None
    delivery_note_line_id: int | None = None
    item_id: int
    description: str | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    unit_price: Decimal | None = None
    discount_amount: Decimal | None = None
    discount_percentage: Decimal | None = None
    tax_rate: Decimal | None = None
    tax_amount: Decimal
    line_total: Decimal

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    customer_id: int
    sales_order_id: int | None = None
    delivery_note_id: int | None = None
    invoice_date: datetime
    due_date: datetime
    currency_id: int | None = None
    price_list_id: int | None = None
    payment_terms_id: int | None = None
    billing_address: str | None = None
    status: Status
    tax_rate: Decimal
    subtotal_amount: Decimal
    total_discount_amount: Decimal
    total_tax_amount: Decimal
    grand_total: Decimal
    paid_amount: Decimal
    outstanding_amount: Decimal
    remarks: str | None = None

    lines: list[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    sales_order_line_id: int | None = None
    delivery_note_line_id: int | None = None
    item_id: int
    description: str | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    unit_price: Decimal | None = None
    discount_amount: Decimal | None = None
    discount_percentage: Decimal | None = None
    tax_rate: Decimal | None = None

class HeaderCreate(BaseModel):
    document_number: str
    customer_id: int
    sales_order_id: int | None = None
    delivery_note_id: int | None = None
    invoice_date: datetime
    currency_id: int | None = None
    price_list_id: int | None = None
    payment_terms_id: int | None = None
    billing_address: str | None = None
    tax_rate: Decimal
    paid_amount: Decimal
    remarks: str | None = None

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    sales_order_line_id: int | None = None
    delivery_note_line_id: int | None = None
    item_id: int | None = None
    description: str | None = None
    quantity: Decimal | None = None
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    unit_price: Decimal | None = None
    discount_amount: Decimal | None = None
    discount_percentage: Decimal | None = None
    tax_rate: Decimal | None = None

class HeaderUpdate(BaseModel):
    customer_id: int | None = None
    sales_order_id: int | None = None
    delivery_note_id: int | None = None
    invoice_date: datetime | None = None
    currency_id: int | None = None
    price_list_id: int | None = None
    payment_terms_id: int | None = None
    billing_address: str | None = None
    tax_rate: Decimal | None = None
    paid_amount: Decimal | None = None
    remarks: str | None = None

    lines: List[LineUpdate] | None = None