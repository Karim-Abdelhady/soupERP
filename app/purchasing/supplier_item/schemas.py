from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class SupplierItemResponse(BaseModel):
    id: int
    supplier_id: int
    item_id: int
    supplier_item_code: str
    supplier_item_name: str
    purchase_uom_id: int
    conversion_factor: Decimal
    minimum_order_qty: Decimal
    lead_time_days: datetime
    last_purchase_price: Decimal | None = None
    is_active: bool

    class Config:
        from_attributes = True

class SupplierItemCreate(BaseModel):
    supplier_id: int
    item_id: int
    supplier_item_code: str
    supplier_item_name: str
    purchase_uom_id: int
    conversion_factor: Decimal
    minimum_order_qty: Decimal
    lead_time_days: datetime
    last_purchase_price: Decimal | None = None

class SupplierItemUpdate(BaseModel):
    supplier_id: int | None = None
    item_id: int | None = None
    supplier_item_code: str | None = None
    supplier_item_name: str | None = None
    purchase_uom_id: int | None = None
    conversion_factor: Decimal | None = None
    minimum_order_qty: Decimal | None = None
    lead_time_days: datetime | None = None
    last_purchase_price: Decimal | None = None

class Activation(BaseModel):
    is_active: bool | None = None

    class Config:
        from_attributes = True