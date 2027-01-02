from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Text, DateTime
from datetime import datetime
from database.database import Base
from app.accounting.foundations.accounting_periods.enums import Status

class AccountingPeriod(Base):
    __tablename__ = "accountingperiods"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    fiscal_year_id: Mapped[int] = mapped_column(ForeignKey("fiscalyears.id"), nullable=False)
    period_name: Mapped[str] = mapped_column(Text, nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.OPEN.value, nullable=False)
    closed_by: Mapped[str] = mapped_column(nullable=True)
    closed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    company: Mapped["Company"] = relationship("Company") #type: ignore
    fiscal_year: Mapped["FiscalYear"] = relationship("FiscalYear") #type: ignore