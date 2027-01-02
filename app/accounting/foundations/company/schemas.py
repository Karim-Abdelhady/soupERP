from pydantic import BaseModel
from datetime import datetime

class CompanyResponse(BaseModel):
    id: int
    company_code: str
    company_name: str
    vat_registeration_number: str
    default_currency_id: int
    country: str
    address: str
    phone: str
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True

class CompanyCreate(BaseModel):
    company_code: str
    company_name: str
    vat_registereation_number: str
    default_currency_id: int
    country: str
    address: str
    phone: str
    email: str

class CompanyUpdate(BaseModel):
    company_code: str | None = None
    company_name: str | None = None
    vat_registeration_number: str | None = None
    default_currency_id: int | None = None
    country: str | None = None
    address: str | None = None
    phone: str | None = None
    email: str | None = None

class ActivateCompany(BaseModel):
    is_active: bool | None = None