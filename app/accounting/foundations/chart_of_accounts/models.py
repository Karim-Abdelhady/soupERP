from database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, String
from app.accounting.foundations.chart_of_accounts.enums import AccountType, NormalBalance, RootType
from typing import List
from datetime import datetime, timezone

class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    account_code: Mapped[str] = mapped_column(unique=True, nullable=False)
    account_name: Mapped[str] = mapped_column(Text, nullable=False)
    parent_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    account_type: Mapped[AccountType] = mapped_column(String(50), default = None, nullable=False)
    root_type: Mapped[RootType] = mapped_column(String(50), default = None, nullable=False)
    normal_balance: Mapped[NormalBalance] = mapped_column(String(50), default = NormalBalance.CREDIT.value, nullable=False)
    is_group: Mapped[bool] = mapped_column(default = False, nullable=False)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)
    is_frozen: Mapped[bool] = mapped_column(default = False, nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)

    company: Mapped["Company"] = relationship("Company") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    parent: Mapped["Account"] = relationship("Account", remote_side=[id], back_populates="children")
    children: Mapped[List["Account"]] = relationship("Account", back_populates="parent")