from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from app.sales.returns.sales_return.enums import ReturnStatus, ReturnCondition
from typing import List

class LineResponse(BaseModel):
    id: int
    sales_return_id: int
    delivery_note_line_id: int
    sales_invoice_line_id: int | None = None
    item_id: int | None = None
    quantity: Decimal
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    stock_quantity: Decimal
    condition: ReturnCondition
    batch_id: int | None = None
    reason: str | None = None

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    customer_id: int
    delivery_note_id: int
    sales_invoice_id: int | None = None
    return_date: datetime
    reason: str
    warehouse_id: int
    status: ReturnStatus
    remarks: str | None = None
    created_by: str

    lines: List[LineResponse]

    class Config:
        from_attributes = True

class LineCreate(BaseModel):
    delivery_note_line_id: int
    sales_invoice_line_id: int | None = None
    item_id: int | None = None
    quantity: Decimal
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    condition: ReturnCondition
    batch_id: int | None = None
    reason: str | None = None

class HeaderCreate(BaseModel):
    document_number: str
    customer_id: int
    delivery_note_id: int
    sales_invoice_id: int | None = None
    return_date: datetime
    reason: str
    warehouse_id: int
    remarks: str

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    delivery_note_line_id: int | None = None
    sales_invoice_line_id: int | None = None
    item_id: int | None = None
    quantity: Decimal | None = None
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    condition: ReturnCondition | None = None
    batch_id: int | None = None
    reason: str | None = None

class HeaderUpdate(BaseModel):
    customer_id: int | None = None
    delivery_note_id: int | None = None
    sales_invoice_id: int | None = None
    return_date: datetime | None = None
    reason: str | None = None
    warehouse_id: int | None = None
    remarks: str | None = None

    lines: List[LineUpdate] | None = None