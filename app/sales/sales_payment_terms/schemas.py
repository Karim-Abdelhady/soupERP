from pydantic import BaseModel
from decimal import Decimal
from typing import List

class PaymentTermResponse(BaseModel):
    id: int
    name: str
    due_days: int
    is_active: bool

    class Config:
        from_attributes = True

class PaymentTermCreate(BaseModel):
    name: str
    due_days: int

class PaymentTermUpdate(BaseModel):
    name: str | None = None
    due_days: int | None = None

class TemplateLineResponse(BaseModel):
    id: int
    template_id: int
    payment_term_id: int
    invoice_portion: Decimal
    description: str

    class Config:
        from_attributes = True

class TemplateHeaderResponse(BaseModel):
    id: int
    template_name: str
    is_active: bool
    lines: List[TemplateLineResponse]

    class Config:
        from_attributes = True

class TemplateLineCreate(BaseModel):
    payment_term_id: int
    invoice_portion: Decimal
    description: str

class TemplateHeaderCreate(BaseModel):
    template_name: str
    lines: List[TemplateLineCreate]

class TemplateLineUpdate(BaseModel):
    payment_term_id: int | None = None
    invoice_portion: Decimal | None = None
    description: str | None = None

class TemplateHeaderUpdate(BaseModel):
    template_name: str | None = None
    lines: List[TemplateLineUpdate] | None = None

class ActivatePaymentTerm(BaseModel):
    is_active: bool | None = None

class ActivatePaymentTermTemplate(BaseModel):
    is_active: bool | None = None