from pydantic import BaseModel
from app.purchasing.quotations.supplier_quotation.enums import Status
from datetime import datetime
from decimal import Decimal
from typing import List

class LineResponse(BaseModel):
    id: int
    supplier_quotation_id: int
    item_id: int
    supplier_item_code: str
    quantity: int
    uom_id: int
    conversion_factor: Decimal
    stock_quantity: Decimal
    unit_price: Decimal
    ordered_qty: Decimal
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_amount: Decimal
    line_total: Decimal
    delivery_date: datetime

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    rfq_id: int | None = None
    supplier_id: int
    quotation_date: datetime
    valid_until: datetime
    currency_id: int
    payment_terms_id: int
    status: Status
    remarks: str | None = None
    subtotal_amount: Decimal
    total_discount_amount: Decimal
    total_tax_amount: Decimal
    grand_total: Decimal
    tax_rate: Decimal

    lines: List[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    item_id: int
    supplier_item_code: str
    quantity: int
    uom_id: int
    conversion_factor: Decimal
    unit_price: Decimal
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    delivery_date: datetime

class HeaderCreate(BaseModel):
    document_number: str
    rfq_id: int
    supplier_id: int
    quotation_date: datetime
    valid_until: datetime
    currency_id: int
    payment_terms_id: int
    remarks: str | None = None
    tax_rate: Decimal

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    item_id: int | None = None
    supplier_item_code: str | None = None
    quantity: int | None = None
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    unit_price: Decimal | None = None
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    delivery_date: datetime | None = None

class HeaderUpdate(BaseModel):
    document_number: str | None = None
    rfq_id: int | None = None
    supplier_id: int | None = None
    quotation_date: datetime | None = None
    valid_until: datetime | None = None
    currency_id: int | None = None
    payment_terms_id: int | None = None
    remarks: str | None = None
    tax_rate: Decimal | None = None

    lines: List[LineUpdate] | None = None
