from database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text
from datetime import datetime, timezone

class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_code: Mapped[str] = mapped_column(unique=True, nullable=False)
    company_name: Mapped[str] = mapped_column(unique=True, nullable=False)
    vat_registeration_number: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    default_currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    country: Mapped[str] = mapped_column(nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    phone: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = None, onupdate= lambda: datetime.now(timezone.utc), nullable=True)

    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    fiscal_year: Mapped["FiscalYear"] = relationship("FiscalYear", back_populates="company") #type: ignore