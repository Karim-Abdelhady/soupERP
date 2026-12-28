from pydantic import BaseModel
from decimal import Decimal
from app.sales.delivery_note.enums import Status, DeliveryStatus
from typing import List
from datetime import datetime

class LineResponse(BaseModel):
    id: int
    delivery_note_id: int
    sales_order_line_id: int | None = None
    item_id: int
    warehouse_id: int | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    stock_quantity: Decimal
    batch_id: int | None = None
    serial_id: int | None = None
    rejected_qty: Decimal | None = None

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    customer_id: int
    sales_order_id: int | None = None
    delivery_date: datetime
    shipping_address: str
    status: Status
    delivery_status: DeliveryStatus
    carrier_name: str | None = None
    tracking_number: str | None = None
    vehicle_number: str | None = None
    remarks: str | None = None
    created_by: str
    submitted_at: datetime | None = None

    lines: List[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    sales_order_line_id: int | None = None
    item_id: int
    warehouse_id: int | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    batch_id: int | None = None
    serial_id: int | None = None

class HeaderCreate(BaseModel):
    document_number: str
    customer_id: int
    sales_order_id: int | None = None
    delivery_date: datetime
    shipping_address: str
    carrier_name: str | None = None
    tracking_number: str | None = None
    vehicle_number: str | None = None
    remarks: str | None = None

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    sales_order_line_id: int | None = None
    item_id: int | None = None
    warehouse_id: int | None = None
    quantity: Decimal | None = None
    uom_id: int | None = None
    conversion_factor: Decimal
    batch_id: int | None = None
    serial_id: int | None = None

class HeaderUpdate(BaseModel):
    customer_id: int | None = None
    sales_order_id: int | None = None
    delivery_date: datetime | None = None
    shipping_address: str | None = None
    carrier_name: str | None = None
    tracking_number: str | None = None
    vehicle_number: str | None = None
    remarks: str | None = None
    
    lines: List[LineUpdate] | None = None

class Remarks(BaseModel):
    remarks: str | None = None

class RejectQuantity(BaseModel):
    line_id: int
    rejected_qty: Decimal | None = None

    header: Remarks | None = None