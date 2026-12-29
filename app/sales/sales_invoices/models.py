from database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey, Text, String, Numeric
from decimal import Decimal
from typing import List
from datetime import datetime, timezone
from app.sales.sales_invoices.enums import Status

class SalesInvoice(Base):
    __tablename__ = "salesinvoices"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique = True, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    sales_order_id: Mapped[int] = mapped_column(ForeignKey("salesorders.id"), nullable=True)
    delivery_note_id: Mapped[int] = mapped_column(ForeignKey("deliverynotes.id"), nullable=True)
    invoice_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = datetime.now(timezone.utc), nullable=False)
    due_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=True)
    price_list_id: Mapped[int] = mapped_column(ForeignKey("pricelists.id"), nullable=True)
    payment_terms_id: Mapped[int] = mapped_column(ForeignKey("salespaymentterms.id"), nullable=True)
    billing_address: Mapped[str] = mapped_column(Text, nullable=True)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    outstanding_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)

    lines: Mapped[List["SalesInvoiceLine"]] = relationship("SalesInvoiceLine", back_populates="header", cascade="all, delete-orphan")
    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    sales_order: Mapped["SalesOrder"] = relationship("SalesOrder") #type: ignore
    delivery_note: Mapped["DeliveryNote"] = relationship("DeliveryNote") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    payment_terms: Mapped["SalesPaymentTerm"] = relationship("SalesPaymentTerm") #type: ignore

class SalesInvoiceLine(Base):
    __tablename__ = "salesinvoicelines"

    id: Mapped[int] = mapped_column(primary_key=True)
    sales_invoice_id: Mapped[int] = mapped_column(ForeignKey("salesinvoices.id"), nullable=False)
    sales_order_line_id: Mapped[int] = mapped_column(ForeignKey("salesorderlines.id"), nullable=True)
    delivery_note_line_id: Mapped[int] = mapped_column(ForeignKey("deliverynotelines.id"), nullable=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    discount_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)

    header: Mapped["SalesInvoice"] = relationship("SalesInvoice", back_populates="lines")
    sales_order_line: Mapped["SalesOrderLine"] = relationship("SalesOrderLine") #type: ignore
    delivery_note_line: Mapped["DeliveryNoteLine"] = relationship("DeliveryNoteLine") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore