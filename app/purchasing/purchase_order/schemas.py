from pydantic import BaseModel
from datetime import datetime
from app.purchasing.purchase_order.enums import Status
from decimal import Decimal
from typing import List

class LineResponse(BaseModel):
    id: int
    purchase_order_id: int
    item_id: int
    uom_id: int
    description: str | None = None
    quantity: int
    conversion_factor: Decimal
    stock_quantity: Decimal
    unit_price: Decimal
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_amount: Decimal
    line_total: Decimal
    warehouse_id: int
    expected_delivery_date: datetime | None = None
    received_qty: Decimal | None = None
    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    supplier_id: int
    supplier_quotation_id: int | None = None
    material_request_id: int | None = None
    order_date: datetime
    schedule_date: datetime
    currency_id: int
    payment_terms_id: int
    billing_address: str
    shipping_address: str
    status: Status
    tax_rate: Decimal
    freight_charge: Decimal
    subtotal_amount: Decimal
    total_tax_amount: Decimal
    grand_total: Decimal
    remarks: str | None = None
    lines: List[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    item_id: int
    uom_id: int
    description: str | None = None
    quantity: int
    conversion_factor: Decimal
    unit_price: Decimal
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    warehouse_id: int
    expected_delivery_date: datetime | None = None

class HeaderCreate(BaseModel):
    document_number: str
    supplier_id: int
    supplier_quotation_id: int | None = None
    material_request_id: int | None = None
    order_date: datetime
    schedule_date: datetime
    currency_id: int
    payment_terms_id: int
    billing_address: str
    shipping_address: str
    tax_rate: Decimal
    freight_charge: Decimal
    remarks: str | None = None
    lines: List[LineCreate]

class LineUpdate(BaseModel):
    item_id: int | None = None
    uom_id: int | None = None
    description: str | None = None
    quantity: int | None = None
    conversion_factor: Decimal | None = None
    unit_price: Decimal | None = None
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    warehouse_id: int | None = None
    expected_delivery_date: datetime | None = None

class HeaderUpdate(BaseModel):
    supplier_id: int | None = None
    supplier_quotation_id: int | None = None
    material_request_id: int | None = None
    order_date: datetime | None = None
    schedule_date: datetime | None = None
    currency_id: int | None = None
    payment_terms_id: int | None = None
    billing_address: str | None = None
    shipping_address: str | None = None
    tax_rate: Decimal | None = None
    freight_charge: Decimal | None = None
    remarks: str | None = None
    lines: List[LineUpdate] | None = None
    