from sqlalchemy.orm import Session
from sqlalchemy import select
from app.accounting.foundations.chart_of_accounts.models import Account
from app.accounting.foundations.chart_of_accounts.enums import NormalBalance

def get_accounts(db: Session):
    statement = (
        select(Account)
    )
    return db.scalars(statement).all()

def get_account_by_id(db: Session, account_id: int):
    statement = (
        select(Account)
        .where(Account.id == account_id)
    )
    return db.scalar(statement)

def get_parent_account_by_id(db: Session, parent_id: int):
    statement = (
        select(Account)
        .where(Account.id == parent_id)
    )
    return db.scalar(statement)

def get_accounts_from_company_id(db: Session, company_id: int):
    statement = (
        select(Account)
        .where(Account.company_id == company_id)
    )
    return db.scalars(statement).all()


def get_frozen_accounts_from_company_id(db: Session, company_id: int):
    statement = (
        select(Account)
        .where(
            Account.company_id == company_id,
            Account.is_frozen.is_(True)
        )
    )
    return db.scalars(statement).all()

def get_activated_accounts_from_company_id(db: Session, company_id: int):
    statement = (
        select(Account)
        .where(
            Account.company_id == company_id,
            Account.is_active.is_(True)
        )
    )
    return db.scalars(statement).all()

def get_deactivated_accounts_from_company_id(db: Session, company_id: int):
    statement = (
        select(Account)
        .where(
            Account.company_id == company_id,
            Account.is_active.is_(False)
        )
    )
    return db.scalars(statement).all()

def get_account_by_code(db: Session, code: str):
    statement = (
        select(Account)
        .where(
            Account.account_code == code,
            Account.is_active.is_(True)
        )
    )
    return db.scalar(statement)

def get_debit_accounts(db: Session):
    statement = (
        select(Account)
        .where(Account.normal_balance == NormalBalance.DEBIT.value)
    )
    return db.scalars(statement).all()

def get_credit_accounts(db: Session):
    statement = (
        select(Account)
        .where(Account.normal_balance == NormalBalance.CREDIT.value)
    )
    return db.scalars(statement).all()

def create_account(db: Session, new_account: Account):
    new_data = Account(**new_account)
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

def update_account(db: Session, update_account: Account):
    db.commit()
    db.refresh(update_account)
    return update_account

def activate_account(db: Session, activate: Account):
    db.commit()
    db.refresh(activate)
    return activate

def freeze_account(db: Session, freeze: Account):
    db.commit()
    db.refresh(freeze)
    return freeze

def group_account(db: Session, group: Account):
    db.commit()
    db.refresh(group)
    return group