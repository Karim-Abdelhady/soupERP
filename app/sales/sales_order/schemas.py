from pydantic import BaseModel
from app.sales.sales_order.enums import Status
from typing import List
from datetime import datetime
from decimal import Decimal

class LineResponse(BaseModel):
    id: int
    sales_order_id: int
    sales_quotation_line_id: int | None = None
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
    delivery_date: datetime | None = None
    delivered_qty: Decimal | None = None
    invoiced_qty: Decimal | None = None

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    customer_id: int
    price_list_id: int | None = None
    sales_quotation_id: int | None = None
    order_date: datetime
    delivery_date: datetime
    currency_id: int
    payment_terms_id: int
    billing_address: str
    shipping_address: str
    status: Status
    tax_rate: Decimal
    subtotal_amount: Decimal
    total_discount_amount: Decimal
    total_tax_amount: Decimal
    grand_total: Decimal
    remarks: str | None = None
    created_by: str
    submitted_at: datetime | None = None

    lines: List[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    sales_quotation_line_id: int | None = None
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
    delivery_date: datetime | None = None

class HeaderCreate(BaseModel):
    document_number: str
    customer_id: int
    price_list_id: int | None = None
    sales_quotation_id: int | None = None
    order_date: datetime
    delivery_date: datetime
    currency_id: int
    payment_terms_id: int
    billing_address: str
    shipping_address: str
    tax_rate: Decimal
    remarks: str

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    sales_quotation_line_id: int | None = None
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
    delivery_date: datetime | None = None

class HeaderUpdate(BaseModel):
    customer_id: int | None = None
    price_list_id: int | None = None
    sales_quotation_id: int | None = None
    order_date: datetime | None = None
    delivery_date: datetime | None = None
    currency_id: int | None = None
    payment_terms_id: int | None = None
    billing_address: str | None = None
    shipping_address: str | None = None
    tax_rate: Decimal | None = None
    remarks: str | None = None

    lines: List[LineUpdate] | None = None