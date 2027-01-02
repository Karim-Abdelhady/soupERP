from pydantic import BaseModel
from datetime import datetime
from app.accounting.foundations.accounting_periods.enums import Status

class PeriodResponse(BaseModel):
    id: int
    company_id: int
    fiscal_year_id: int
    period_name: str
    start_date: datetime
    end_date: datetime
    status: Status
    closed_by: str | None = None
    closed_at: datetime | None = None

    class Config:
        from_attributes = True

class PeriodCreate(BaseModel):
    company_id: int
    fiscal_year_id: int
    period_name: str
    start_date: datetime
    end_date: datetime

class PeriodUpdate(BaseModel):
    company_id: int | None = None
    fiscal_year_id: int | None = None
    period_name: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None