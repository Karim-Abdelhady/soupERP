from pydantic import BaseModel
from datetime import datetime
from app.purchasing.purchase_invoice.enums import Status, has_price_discrepancy, has_quantity_discrepancy
from decimal import Decimal
from typing import List

class LineResponse(BaseModel):
    id: int
    purchase_invoice_id: int
    purchase_order_line_id: int | None = None
    purchase_receipt_line_id: int | None = None
    item_id: int
    description: str | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    unit_price: Decimal
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    tax_amount: Decimal
    line_total: Decimal
    has_price_discrepancy_status: has_price_discrepancy
    po_variance_amount: Decimal
    pr_variance_amount: Decimal
    has_quantity_discrepancy_status: has_quantity_discrepancy
    po_quantity_difference_amount: Decimal
    pr_quantity_difference_amount: Decimal

    class Config:
        from_attributes = True

class HeaderResponse(BaseModel):
    id: int
    document_number: str
    supplier_invoice_number: str
    supplier_id: int
    purchase_order_id: int | None = None
    purchase_receipt_id: int | None = None
    payment_term_id: int
    invoice_date: datetime
    due_date: datetime
    currency_id: int
    tax_rate: Decimal
    status: Status
    subtotal_amount: Decimal
    total_discount_amount: Decimal
    total_tax_amount: Decimal
    grand_total: Decimal
    outstanding_amount: Decimal
    has_price_discrepancy_status: has_price_discrepancy
    has_quantity_discrepancy_status: has_quantity_discrepancy

    lines: List[LineResponse] = []

class LineCreate(BaseModel):
    purchase_order_line_id: int | None = None
    purchase_receipt_line_id: int | None = None
    item_id: int
    description: str | None = None
    quantity: Decimal
    uom_id: int
    conversion_factor: Decimal
    unit_price: Decimal
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None

class HeaderCreate(BaseModel):
    document_number: str
    supplier_invoice_number: str
    supplier_id: int
    purchase_order_id: int | None = None
    purchase_receipt_id: int | None = None
    payment_term_id: int    
    due_date: datetime | None = None
    invoice_date: datetime
    currency_id: int
    tax_rate: Decimal

    lines: List[LineCreate]

class LineUpdate(BaseModel):
    purchase_invoice_id: int | None = None
    purchase_order_line_id: int | None = None
    purchase_receipt_line_id: int | None = None
    item_id: int | None = None
    description: str | None = None
    quantity: Decimal | None = None
    uom_id: int | None = None
    conversion_factor: Decimal | None = None
    unit_price: Decimal | None = None
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None

class HeaderUpdate(BaseModel):
    supplier_invoice_number: str | None = None
    supplier_id: int | None = None
    purchase_order_id: int | None = None
    purchase_receipt_id: int | None = None
    payment_term_id: int | None = None  
    due_date: datetime | None = None  
    invoice_date: datetime | None = None
    currency_id: int | None = None
    tax_rate: Decimal | None = None

    lines: List[LineCreate] | None = None