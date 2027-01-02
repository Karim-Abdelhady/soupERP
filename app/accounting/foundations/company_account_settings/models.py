from database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey

class CompanyAccountSettings(Base):
    __tablename__ = "companyaccountsettings"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    account_receivable_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    account_payable_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    sales_income_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    purchase_expense_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    inventory_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    cost_of_goods_sold_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    cash_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    bank_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    tax_payable_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    tax_receivable_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    retained_earning_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True)

    company: Mapped["Company"] = relationship("Company") #type: ignore
    account_receivable: Mapped["Account"] = relationship(foreign_keys=[account_receivable_id]) #type: ignore
    account_payable: Mapped["Account"] = relationship(foreign_keys=[account_payable_id]) #type: ignore
    sales_income: Mapped["Account"] = relationship(foreign_keys=[sales_income_account_id]) #type: ignore
    purchase_expense: Mapped["Account"] = relationship(foreign_keys=[purchase_expense_account_id]) #type: ignore
    inventory: Mapped["Account"] = relationship(foreign_keys=[inventory_account_id]) #type: ignore
    cost_of_goods_sold: Mapped["Account"] = relationship(foreign_keys=[cost_of_goods_sold_account_id]) #type: ignore
    cash: Mapped["Account"] = relationship(foreign_keys=[cash_account_id]) #type: ignore
    bank: Mapped["Account"] = relationship(foreign_keys=[bank_account_id]) #type: ignore
    tax_payable: Mapped["Account"] = relationship(foreign_keys=[tax_payable_account_id]) #type: ignore
    tax_receivable: Mapped["Account"] = relationship(foreign_keys=[tax_receivable_account_id]) #type: ignore
    retained_earning: Mapped["Account"] = relationship(foreign_keys=[retained_earning_account_id]) #type: ignore