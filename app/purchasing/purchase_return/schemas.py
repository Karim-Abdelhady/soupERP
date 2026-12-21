from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from app.purchasing.purchase_return.enums import Status
from typing import List

class LineResponse(BaseModel):
    id: int
    purchase_return_id: int
    item_id: int
    warehouse_id: int | None = None
    purchase_receipt_line_id: int | None = None
    purchase_receipt_line_id: int | None = None
    quantity: int
    uom_id: int
    conversion_factor: Decimal
    stock_quantity: Decimal
    unit_cost: Decimal
    batch_id: int | None = None
    serial_id: int | None = None

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    supplier_id: int
    purchase_receipt_id: int | None = None
    purchase_invoice_id: int | None = None
    return_date: datetime
    reason: str
    status: Status
    remarks: str | None = None
    lines: List[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    warehouse_id: int | None = None
    purchase_receipt_line_id: int | None = None
    purchase_invoice_line_id: int | None = None
    quantity: int
    batch_id: int | None = None
    serial_id: int | None = None

class HeaderCreate(BaseModel):
    document_number: str
    supplier_id: int
    purchase_receipt_id: int | None = None
    purchase_invoice_id: int | None = None
    return_date: datetime
    reason: str
    remarks: str | None = None
    lines: List[LineCreate]

class LineUpdate(BaseModel):
    warehouse_id: int | None = None
    purchase_receipt_line_id: int | None = None
    purchase_invoice_line_id: int | None = None
    quantity: int | None = None
    batch_id: int | None = None
    serial_id: int | None = None

class HeaderUpdate(BaseModel):
    supplier_id: int | None = None
    purchase_receipt_id: int | None = None
    purchase_invoice_id: int | None = None
    return_date: datetime | None = None
    reason: str | None = None
    remarks: str | None = None
    lines: List[LineUpdate] | None = None