from pydantic import BaseModel
from datetime import datetime
from app.purchasing.purchase_receipt.enums import Status
from decimal import Decimal
from typing import List

class LineResponse(BaseModel):
    id: int
    purchase_receipt_id: int
    purchase_order_lines_id: int | None = None
    item_id: int
    warehouse_id: int
    uom_id: int
    conversion_factor: Decimal
    received_quantity: Decimal
    rejected_quantity: Decimal
    accepted_quantity: Decimal
    invoiced_qty: Decimal | None = None
    returned_qty: Decimal | None = None
    stock_quantity: Decimal
    unit_price: Decimal | None = None
    batch_id: int | None = None
    serial_id: int | None = None

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    purchase_order_id: int | None = None
    receipt_date: datetime
    status: Status
    set_warehouse_id: int | None = None
    remarks: str | None = None
    lines: List[LineResponse] = []

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    purchase_order_lines_id: int | None = None
    item_id: int
    warehouse_id: int | None = None
    uom_id: int
    conversion_factor: Decimal
    received_quantity: Decimal
    rejected_quantity: Decimal
    unit_price: Decimal | None = None
    batch_id: int | None = None
    serial_id: int | None = None

class HeaderCreate(BaseModel):
    document_number: str
    purchase_order_id: int | None = None
    receipt_date: datetime
    set_warehouse_id: int | None = None
    remarks: str | None = None
    lines: List[LineCreate]

class LineUpdate(BaseModel):
    purchase_order_lines_id: int | None = None
    item_id: int | None = None
    warehouse_id: int | None = None
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    received_quantity: Decimal | None = None
    rejected_quantity: Decimal | None = None
    unit_price: Decimal | None = None
    batch_id: int | None = None
    serial_id: int | None = None

class HeaderUpdate(BaseModel):
    purchase_order_id: int | None = None
    receipt_date: datetime | None = None
    set_warehouse_id: int | None = None
    remarks: str | None = None
    lines: List[LineUpdate] | None = None