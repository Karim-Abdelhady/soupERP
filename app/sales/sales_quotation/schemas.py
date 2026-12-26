from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal
from app.sales.sales_quotation.enums import Status
from typing import List

class LineResponse(BaseModel):
    id: int
    quotation_id: int
    item_id: int
    description: str | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    stock_quantity: Decimal
    unit_price: Decimal | None = None
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_rate: Decimal | None = None
    tax_amount: Decimal
    line_total: Decimal
    warehouse_id: int | None = None

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    customer_id: int
    quotation_date: datetime
    valid_until: datetime
    currency_id: int
    price_list_id: int
    payment_terms_id: int
    billing_address: str
    shipping_address: str
    status: Status
    subtotal_amount: Decimal
    total_discount_amount: Decimal
    total_tax_amount: Decimal
    grand_total: Decimal
    tax_rate: Decimal
    created_by: str
    submitted_at: datetime

    lines: List[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    item_id: int
    description: str | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    unit_price: Decimal | None = None
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_rate: Decimal | None = None
    warehouse_id: int | None = None

class HeaderCreate(BaseModel):
    document_number: str
    customer_id: int
    quotation_date: datetime
    valid_until: datetime
    currency_id: int
    price_list_id: int
    payment_terms_id: int
    billing_address: str
    shipping_address: str
    tax_rate: Decimal

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    item_id: int | None = None
    description: str | None = None
    quantity: Decimal | None = None
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    unit_price: Decimal | None = None
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_rate: Decimal | None = None
    warehouse_id: int | None = None

class HeaderUpdate(BaseModel):
    customer_id: int | None = None
    quotation_date: datetime | None = None
    valid_until: datetime | None = None
    currency_id: int | None = None
    price_list_id: int | None = None
    payment_terms_id: int | None = None
    billing_address: str | None = None
    shipping_address: str | None = None
    tax_rate: Decimal | None = None

    lines: List[LineUpdate] | None = None