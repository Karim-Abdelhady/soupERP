from pydantic import BaseModel
from app.sales.pricing_rules.enums import RuleType
from decimal import Decimal
from datetime import datetime

class RuleResponse(BaseModel):
    id: int
    name: str
    rule_type: RuleType
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    fixed_price: Decimal | None = None
    min_quantity: Decimal | None = None
    max_quantity: Decimal | None = None
    customer_group_id: int | None = None
    customer_id: int | None = None
    item_id: int | None = None
    price_list_id: int | None = None
    valid_from: datetime
    valid_until: datetime
    priority: int
    is_active: bool

    class Config:
        from_attributes = True

class RuleCreate(BaseModel):
    name: str
    rule_type: RuleType
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    fixed_price: Decimal | None = None
    min_quantity: Decimal | None = None
    max_quantity: Decimal | None = None
    customer_group_id: int | None = None
    customer_id: int | None = None
    item_id: int | None = None
    price_list_id: int | None = None
    valid_from: datetime
    valid_until: datetime
    priority: int

class RuleUpdate(BaseModel):
    name: str | None = None
    rule_type: RuleType | None = None
    discount_percentage: Decimal | None = None
    discount_amount: Decimal | None = None
    fixed_price: Decimal | None = None
    min_quantity: Decimal | None = None
    max_quantity: Decimal | None = None
    customer_group_id: int | None = None
    customer_id: int | None = None
    item_id: int | None = None
    price_list_id: int | None = None
    valid_from: datetime | None = None
    valid_until: datetime | None = None
    priority: int | None = None

class Activation(BaseModel):
    is_active: bool