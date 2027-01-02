from pydantic import BaseModel
from datetime import datetime

class YearResponse(BaseModel):
    id: int
    company_id: int
    year_name: str
    start_date: datetime
    end_date: datetime | None = None
    is_closed: bool
    is_active: bool
    created_at: datetime

class YearCreate(BaseModel):
    company_id: int
    year_name: str
    start_date: datetime

class YearUpdate(BaseModel):
    company_id: int | None = None
    year_name: str | None = None
    start_date: datetime | None = None

class OpenCloseYear(BaseModel):
    is_closed: bool

class Activation(BaseModel):
    is_active: bool