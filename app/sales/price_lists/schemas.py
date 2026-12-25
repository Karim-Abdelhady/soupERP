from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from app.sales.price_lists.enums import PriceListType

class ListResponse(BaseModel):
    id: int
    name: str
    currency_id: int
    price_list_type: PriceListType
    is_active: bool

    class Config:
        from_attributes = True

class ListCreate(BaseModel):
    name: str
    currency_id: int
    price_list_type: PriceListType

class ListUpdate(BaseModel):
    name: str | None = None
    currency_id: int | None = None
    price_list_type: PriceListType | None = None

class PriceResponse(BaseModel):
    id: int
    item_id: int
    price_list_id: int
    uom_id: int
    price: Decimal
    min_quantity: Decimal
    valid_from: datetime
    valid_until: datetime
    is_active: bool

    class Config:
        from_attributes = True

class PriceCreate(BaseModel):
    item_id: int
    price_list_id: int
    uom_id: int
    price: Decimal
    min_quantity: Decimal
    valid_from: datetime
    valid_until: datetime

class PriceUpdate(BaseModel):
    item_id: int | None = None
    price_list_id: int | None = None
    uom_id: int | None = None
    price: Decimal | None = None
    min_quantity: Decimal | None = None
    valid_from: datetime | None = None
    valid_until: datetime | None = None

class ActivateList(BaseModel):
    is_active: bool

class ActivatePrice(BaseModel):
    is_active: bool