from pydantic import BaseModel

class SettingResponse(BaseModel):
    id: int
    company_id: int
    account_receivable_id: int | None = None
    account_payable_id: int | None = None
    sales_income_account_id: int | None = None
    purchase_expense_account_id: int | None = None
    inventory_account_id: int | None = None
    cost_of_goods_sold_account_id: int | None = None
    cash_account_id: int | None = None
    bank_account_id: int | None = None
    tax_payable_account_id: int | None = None
    tax_receivable_amount_id: int | None = None
    retained_earning_account_id: int | None = None

    class Config:
        from_attributes = True

class SettingCreate(BaseModel):
    company_id: int
    account_receivable_id: int | None = None
    account_payable_id: int | None = None
    sales_income_account_id: int | None = None
    purchase_expense_account_id: int | None = None
    inventory_account_id: int | None = None
    cost_of_goods_sold_account_id: int | None = None
    cash_account_id: int | None = None
    bank_account_id: int | None = None
    tax_payable_account_id: int | None = None
    tax_receivable_amount_id: int | None = None
    retained_earning_account_id: int | None = None

class SettingUpdate(BaseModel):
    account_receivable_id: int | None = None
    account_payable_id: int | None = None
    sales_income_account_id: int | None = None
    purchase_expense_account_id: int | None = None
    inventory_account_id: int | None = None
    cost_of_goods_sold_account_id: int | None = None
    cash_account_id: int | None = None
    bank_account_id: int | None = None
    tax_payable_account_id: int | None = None
    tax_receivable_amount_id: int | None = None
    retained_earning_account_id: int | None = None