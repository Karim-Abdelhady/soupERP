from fastapi import HTTPException, status
from app.accounting.foundations.chart_of_accounts.enums import AccountType, RootType, NormalBalance
from app.accounting.foundations.chart_of_accounts import repository
from app.accounting.foundations.company import repository as companyRepository
from app.systemadministration.currencies import repository as currencyRepository
from sqlalchemy.orm import Session
from app.accounting.foundations.chart_of_accounts.schemas import AccountCreate, AccountUpdate, AccountResponse, RootType, AccountType, NormalBalance
from datetime import datetime, timezone

def get_accounts(db: Session):
    accounts = repository.get_accounts(db)
    if not accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No accounts were found")
    return accounts

def get_account_by_id(db: Session, account_id: int):
    account = repository.get_account_by_id(db, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account ID is not found")
    return account

def get_accounts_from_company_id(db: Session, company_id: int):
    accounts = repository.get_accounts_from_company_id(db, company_id)
    if not accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID do not have accounts")
    return accounts

def get_frozen_accounts_from_company_id(db: Session, company_id: int):
    accounts = repository.get_frozen_accounts_from_company_id(db, company_id)
    if not accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID do not have frozen accounts")
    return accounts

def get_activated_accounts_from_company_id(db: Session, company_id: int):
    accounts = repository.get_activated_accounts_from_company_id(db, company_id)
    if not accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID do not have activated accounts")
    return accounts

def get_deactivated_accounts_from_company_id(db: Session, company_id: int):
    accounts = repository.get_deactivated_accounts_from_company_id(db, company_id)
    if not accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID do not have deactivated accounts")
    return accounts

def get_debit_accounts(db: Session):
    accounts = repository.get_debit_accounts(db)
    if not accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No debit accounts were found")
    return accounts

def get_credit_accounts(db: Session):
    accounts = repository.get_credit_accounts(db)
    if not accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No credit accounts were found")
    return accounts

def create_account(db: Session, new_account: AccountCreate):
    existing_account = repository.get_account_by_code(db, new_account.account_code)
    if existing_account is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account with code already exists")

    company = companyRepository.get_company_by_id(db, new_account.company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
    if not company.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")

    if new_account.currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, new_account.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    root_type = getattr(new_account.root_type, "value", new_account.root_type)

    parent_id = new_account.parent_account_id
    if parent_id is not None:
        parent = repository.get_parent_account_by_id(db, parent_id)
        if parent is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Parent ID is not found")
        if not parent.is_group:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Parent account must be a group account")
        if parent.company_id != new_account.company_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Parent account must belong to the same company")
        if parent.root_type != root_type:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account root type must match its parent account")
    
    if root_type in (RootType.ASSET.value, RootType.EXPENSE.value):
        normal_balance = NormalBalance.DEBIT.value
    else:
        normal_balance = NormalBalance.CREDIT.value

    account_type = getattr(new_account.account_type, "value", new_account.account_type)
    if account_type == AccountType.NONE.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account type cannot be none")

    new_data = {
        "company_id": new_account.company_id,
        "account_code": new_account.account_code,
        "account_name": new_account.account_name,
        "parent_account_id": new_account.parent_account_id,
        "account_type": account_type,
        "root_type": root_type,
        "normal_balance": normal_balance,
        "is_group": bool(new_account.is_group),
        "is_active": True,
        "is_frozen": False,
        "currency_id": new_account.currency_id,
        "created_at": datetime.now(timezone.utc)
    }
    return repository.create_account(db, new_data)

def update_account(db: Session, account_id: int, update_account: AccountUpdate):
    account = repository.get_account_by_id(db, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account ID is not found")
    if not account.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if account.company_id is not None:
        company = companyRepository.get_company_by_id(db, account.company_id)
        if company is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Company ID is not found")
        if not company.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Company ID is inactive")

    if account.currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, account.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    root_type = getattr(account.root_type, "value", account.root_type)
    parent_id = account.parent_account_id
    if parent_id is not None:
        parent = repository.get_parent_account_by_id(db, parent_id)
        if parent is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Parent ID is not found")
        if not parent.is_group:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Parent account must be a group account")
        if parent.company_id != account.company_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Parent account must belong to the same company")
        if parent.root_type != root_type:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account root type must match its parent account")

    if root_type in (RootType.ASSET.value, RootType.EXPENSE.value):
        normal_balance = NormalBalance.DEBIT.value
    else:
        normal_balance = NormalBalance.CREDIT.value

    if account.account_type == RootType.NONE.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account type cannot be none")

    update_data = update_account.model_dump(exclude_unset=True)
    update_data["normal_balance"] = normal_balance
    update_data["root_type"] = root_type
    update_data["is_active"] = True
    for key, value in update_data.items():
        setattr(account, key, value)

    return repository.update_account(db, account)

def group_account(db: Session, account_id: int):
    account = repository.get_account_by_id(db, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account ID is not found")
    if not account.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if not account.is_group:
        account.is_group = True
    else:
        if account.children is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account cannot be set to False since it has children")
        account.is_group = False

    return repository.group_account(db, account)

def activate_account(db: Session, account_id: int):
    account = repository.get_account_by_id(db, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account ID is not found")
    
    if not account.is_active:
        account.is_active = True
    else:
        account.is_active = False

    return repository.activate_account(db, account)

def freeze_account(db: Session, account_id: int):
    account = repository.get_account_by_id(db, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Account ID is not found")
    if not account.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Account ID is inactive")

    if not account.is_frozen:
        account.is_frozen = True
    else:
        account.is_frozen = False

    return repository.freeze_account(db, account)
