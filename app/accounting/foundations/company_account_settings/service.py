from app.accounting.foundations.company_account_settings import repository
from app.accounting.foundations.chart_of_accounts import repository as accountRepository
from app.accounting.foundations.company import repository as companyRepository
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.accounting.foundations.company_account_settings.schemas import SettingCreate, SettingResponse, SettingUpdate

def get_settings(db: Session):
    settings = repository.get_settings(db)
    if not settings:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Company Account Settings were found")
    return settings

def get_setting_by_id(db: Session, setting_id: int):
    setting = repository.get_setting_by_id(db, setting_id)
    if setting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Setting ID is not found")
    return setting

def get_setting_by_company_id(db: Session, company_id: int):
    setting = repository.get_setting_by_company_id(db, company_id)
    if setting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID does not have a Setting")
    return setting

def create_setting(db: Session, new_setting: SettingCreate):
    existing_company = repository.get_setting_by_company_id(db, new_setting.company_id)
    if existing_company is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company already have its settings")

    company = companyRepository.get_company_by_id(db, new_setting.company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
    if not company.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")

    if new_setting.account_receivable_id is not None:
        account_receivable = accountRepository.get_account_by_id(db, new_setting.account_receivable_id)
        if account_receivable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account Receivable ID is not found")
        if not account_receivable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if new_setting.account_payable_id is not None:
        account_payable = accountRepository.get_account_by_id(db, new_setting.account_payable_id)
        if account_payable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account Payable ID is not found")
        if not account_payable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if new_setting.sales_income_account_id is not None:
        sales_income = accountRepository.get_account_by_id(db, new_setting.sales_income_account_id)
        if sales_income is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Income Account ID is not found")
        if not sales_income.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if new_setting.purchase_expense_account_id is not None:
        purchase_expense = accountRepository.get_account_by_id(db, new_setting.purchase_expense_account_id)
        if purchase_expense is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Expense Account ID is not found")
        if not purchase_expense.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if new_setting.inventory_account_id is not None:
        inventory = accountRepository.get_account_by_id(db, new_setting.inventory_account_id)
        if inventory is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Inventory Account ID is not found")
        if not inventory.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if new_setting.cost_of_goods_sold_account_id is not None:
        cog = accountRepository.get_account_by_id(db, new_setting.cost_of_goods_sold_account_id)
        if cog is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Cost of Goods Sold Account ID is not found")
        if not cog.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")


    if new_setting.cash_account_id is not None:
        cash = accountRepository.get_account_by_id(db, new_setting.cash_account_id)
        if cash is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Cash Account ID is not found")
        if not cash.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if new_setting.bank_account_id is not None:
        bank = accountRepository.get_account_by_id(db, new_setting.bank_account_id)
        if bank is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Bank Account ID is not found")
        if not bank.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if new_setting.tax_payable_account_id is not None:
        tax_payable = accountRepository.get_account_by_id(db, new_setting.tax_payable_account_id)
        if tax_payable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Tax Payable Account ID is not found")
        if not tax_payable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
    
    if new_setting.tax_receivable_amount_id is not None:
        tax_receivable = accountRepository.get_account_by_id(db, new_setting.tax_receivable_amount_id)
        if tax_receivable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Tax Receivable Account ID is not found")
        if not tax_receivable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if new_setting.retained_earning_account_id is not None:
        retained_earning = accountRepository.get_account_by_id(db, new_setting.retained_earning_account_id)
        if retained_earning is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Retained Earning Account ID is not found")
        if not retained_earning.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    new_data = {
        "company_id": new_setting.company_id,
        "account_receivable_id": new_setting.account_receivable_id,
        "account_payable_id": new_setting.account_payable_id,
        "sales_income_account_id": new_setting.sales_income_account_id,
        "purchase_expense_account_id": new_setting.purchase_expense_account_id,
        "inventory_account_id": new_setting.inventory_account_id,
        "cost_of_goods_sold_account_id": new_setting.cost_of_goods_sold_account_id,
        "cash_account_id": new_setting.cash_account_id,
        "bank_account_id": new_setting.bank_account_id,
        "tax_payable_account_id": new_setting.tax_payable_account_id,
        "tax_receivable_account_id": new_setting.tax_receivable_amount_id,
        "retained_earning_account_id": new_setting.retained_earning_account_id
    }
    return repository.create_setting(db, new_data)
    
def update_setting(db: Session, company_id: int, update_setting: SettingUpdate):
    setting = repository.get_setting_by_company_id(db, company_id)
    if setting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company Account Setting ID is not found")
 
    if setting.account_receivable_id is not None:
        account_receivable = accountRepository.get_account_by_id(db, setting.account_receivable_id)
        if account_receivable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account Receivable ID is not found")
        if not account_receivable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if setting.account_payable_id is not None:
        account_payable = accountRepository.get_account_by_id(db, setting.account_payable_id)
        if account_payable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account Payable ID is not found")
        if not account_payable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if setting.sales_income_account_id is not None:
        sales_income = accountRepository.get_account_by_id(db, setting.sales_income_account_id)
        if sales_income is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Income Account ID is not found")
        if not sales_income.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if setting.purchase_expense_account_id is not None:
        purchase_expense = accountRepository.get_account_by_id(db, setting.purchase_expense_account_id)
        if purchase_expense is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Expense Account ID is not found")
        if not purchase_expense.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if setting.inventory_account_id is not None:
        inventory = accountRepository.get_account_by_id(db, setting.inventory_account_id)
        if inventory is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Inventory Account ID is not found")
        if not inventory.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if setting.cost_of_goods_sold_account_id is not None:
        cog = accountRepository.get_account_by_id(db, setting.cost_of_goods_sold_account_id)
        if cog is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Cost of Goods Sold Account ID is not found")
        if not cog.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")


    if setting.cash_account_id is not None:
        cash = accountRepository.get_account_by_id(db, setting.cash_account_id)
        if cash is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Cash Account ID is not found")
        if not cash.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if setting.bank_account_id is not None:
        bank = accountRepository.get_account_by_id(db, setting.bank_account_id)
        if bank is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Bank Account ID is not found")
        if not bank.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if setting.tax_payable_account_id is not None:
        tax_payable = accountRepository.get_account_by_id(db, setting.tax_payable_account_id)
        if tax_payable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Tax Payable Account ID is not found")
        if not tax_payable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
    
    if setting.tax_receivable_account_id is not None:
        tax_receivable = accountRepository.get_account_by_id(db, setting.tax_receivable_account_id)
        if tax_receivable is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Tax Receivable Account ID is not found")
        if not tax_receivable.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")
   
    if setting.retained_earning_account_id is not None:
        retained_earning = accountRepository.get_account_by_id(db, setting.retained_earning_account_id)
        if retained_earning is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Retained Earning Account ID is not found")
        if not retained_earning.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    update_data = update_setting.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(setting, key, value)

    return repository.update_setting(db, setting)