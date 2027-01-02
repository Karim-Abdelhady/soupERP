from sqlalchemy.orm import Session
from sqlalchemy import select
from app.accounting.foundations.company_account_settings.models import CompanyAccountSettings
from app.accounting.foundations.chart_of_accounts.models import Account

def get_settings(db: Session):
    statement = select(CompanyAccountSettings)
    return db.scalars(statement).all()

def get_setting_by_id(db: Session, setting_id: int):
    statement = (
        select(CompanyAccountSettings)
        .where(CompanyAccountSettings.id == setting_id)
    )
    return db.scalar(statement)

def get_setting_by_company_id(db: Session, company_id: int):
    statement = (
        select(CompanyAccountSettings)
        .where(CompanyAccountSettings.company_id == company_id)
    )
    return db.scalar(statement)

def get_accounts_by_ids(db: Session, account_ids: list[int] | set[int]) -> dict[int, Account]:
    if not account_ids:
        return {}
    statement = select(Account).where(Account.id.in_(account_ids))
    accounts = db.scalars(statement).all()
    return {account.id: account for account in accounts}

def create_setting(db: Session, new_setting: CompanyAccountSettings):
    new_data = CompanyAccountSettings(**new_setting)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_setting(db: Session, update_setting: CompanyAccountSettings):
    db.commit()
    db.refresh(update_setting)
    return update_setting