from pydantic import BaseModel
from datetime import datetime
from app.accounting.foundations.chart_of_accounts.enums import AccountType, RootType, NormalBalance

class AccountResponse(BaseModel):
    id: int
    company_id: int
    account_code: str
    account_name: str
    parent_account_id: int | None = None
    account_type: AccountType
    root_type: RootType
    normal_balance: NormalBalance
    is_group: bool
    is_active: bool
    is_frozen: bool
    currency_id: int | None = None
    created_at: datetime

    class Config:
        from_attributes = True

class AccountCreate(BaseModel):
    company_id: int
    account_code: str
    account_name: str
    parent_account_id: int | None = None
    account_type: AccountType
    root_type: RootType
    is_group: bool
    currency_id: int | None = None

class AccountUpdate(BaseModel):
    company_id: int | None = None
    account_code: str | None = None
    account_name: str | None = None
    parent_account_id: int | None = None
    account_type: AccountType | None = None
    root_type: RootType | None = None
    currency_id: int | None = None