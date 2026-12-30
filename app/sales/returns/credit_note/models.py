from app.sales.returns.credit_note.enums import Status
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, String, Numeric
from typing import List
from database.database import Base
from datetime import datetime, timezone
from decimal import Decimal

class CreditNote(Base):
    __tablename__ = "creditnotes"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    sales_invoice_id: Mapped[int] = mapped_column(ForeignKey("salesinvoices.id"), nullable=False)
    sales_return_id: Mapped[int] = mapped_column(ForeignKey("salesreturns.id"), nullable=True)
    credit_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=True)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)

    lines: Mapped[List["CreditNoteLine"]] = relationship("CreditNoteLine", back_populates="header", cascade = "all, delete-orphan")
    sales_invoice: Mapped["SalesInvoice"] = relationship("SalesInvoice") #type: ignore
    sales_return: Mapped["SalesReturn"] = relationship("SalesReturn") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore

class CreditNoteLine(Base):
    __tablename__ = "creditnotelines"

    id: Mapped[int] = mapped_column(primary_key=True)
    credit_note_id: Mapped[int] = mapped_column(ForeignKey("creditnotes.id"), nullable=False)
    sales_invoice_line_id: Mapped[int] = mapped_column(ForeignKey("salesinvoicelines.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)

    header: Mapped["CreditNote"] = relationship("CreditNote", back_populates="lines")
    sales_invoice_line: Mapped["SalesInvoiceLine"] = relationship("SalesInvoiceLine") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore