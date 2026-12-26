from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Numeric, Text
from database.database import Base
from decimal import Decimal
from typing import List

class SalesPaymentTerm(Base):
    __tablename__ = "salespaymentterms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    due_days: Mapped[int] = mapped_column(default = 0, nullable=False)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

class SalesPaymentTermTemplate(Base):
    __tablename__ = "salespaymenttermstemplate"

    id: Mapped[int] = mapped_column(primary_key=True)
    template_name: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    lines: Mapped[List["SalesPaymentTermTemplateLine"]] = relationship("SalesPaymentTermTemplateLine", back_populates="header", cascade="all, delete-orphan")

class SalesPaymentTermTemplateLine(Base):
    __tablename__ = "salespaymenttermstemplatelines"

    id: Mapped[int] = mapped_column(primary_key=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("salespaymenttermstemplate.id"), nullable=False)
    payment_term_id: Mapped[int] = mapped_column(ForeignKey("salespaymentterms.id"), nullable=False)
    invoice_portion: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    header: Mapped["SalesPaymentTermTemplate"] = relationship("SalesPaymentTermTemplate", back_populates="lines")
    sales_payment_term: Mapped["SalesPaymentTerm"] = relationship("SalesPaymentTerm")