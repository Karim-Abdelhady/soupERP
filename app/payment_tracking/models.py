from app.payment_tracking.enums import Status, PartyType, PaymentType, InvoiceType
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, String, Numeric
from decimal import Decimal
from datetime import datetime, timezone
from database.database import Base
from typing import List

class PaymentEntry(Base):
    __tablename__ = "paymententries"

    id: Mapped[int] = mapped_column(primary_key=True)
    payment_number: Mapped[str] = mapped_column(nullable=False)
    party_type: Mapped[PartyType] = mapped_column(String(50), default = PartyType.CUSTOMER.value, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=True)
    payment_type: Mapped[PaymentType] = mapped_column(String(50), default = PaymentType.RECEIVE.value, nullable=False)
    payment_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    unallocated_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    payment_method: Mapped[str] = mapped_column(Text, nullable=False)
    reference_number: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)

    payment_allocations: Mapped[List["PaymentAllocation"]] = relationship("PaymentAllocation", back_populates="payment_entry", cascade="all, delete-orphan")
    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    supplier: Mapped["Supplier"] = relationship("Supplier") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore

class PaymentAllocation(Base):
    __tablename__ = "paymentallocations"

    id: Mapped[int] = mapped_column(primary_key=True)
    payment_entry_id: Mapped[int] = mapped_column(ForeignKey("paymententries.id"), nullable=False)
    invoice_type: Mapped[InvoiceType] = mapped_column(String(50), default = InvoiceType.SALES_INVOICE.value, nullable=False)
    sales_invoice_id: Mapped[int] = mapped_column(ForeignKey("salesinvoices.id"), nullable=True)
    purchase_invoice_id: Mapped[int] = mapped_column(ForeignKey("purchaseinvoices.id"), nullable=True)
    allocated_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)

    payment_entry: Mapped["PaymentEntry"] = relationship("PaymentEntry", back_populates="payment_allocations")
    sales_invoice: Mapped["SalesInvoice"] = relationship("SalesInvoice") #type: ignore
    purchase_invoice: Mapped["PurchaseInvoice"] = relationship("PurchaseInvoice") #type: ignore