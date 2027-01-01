from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class CIPResponse(BaseModel):
    id: int
    customer_id: int
    item_id: int
    currency_id: int
    uom_id: int
    unit_price: Decimal
    min_quantity: Decimal
    valid_from: datetime
    valid_until: datetime
    is_active: bool

    class Config:
        from_attributes = True

class CIPCreate(BaseModel):
    customer_id: int
    item_id: int
    currency_id: int
    uom_id: int
    unit_price: Decimal
    min_quantity: Decimal
    valid_from: datetime
    valid_until: datetime | None = None

class CIPUpdate(BaseModel):
    customer_id: int | None = None
    item_id: int | None = None
    currency_id: int | None = None
    uom_id: int | None = None
    unit_price: Decimal | None = None
    min_quantity: Decimal | None = None
    valid_from: datetime | None = None
    valid_until: datetime | None = None

class Activation(BaseModel):
    is_active: bool