from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey, Text, String, Numeric
from app.sales.sales_quotation.enums import Status
from typing import List
from database.database import Base
from datetime import datetime, timezone
from decimal import Decimal

class SalesQuotation(Base):
    __tablename__ = "salesquotations"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique = True, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    quotation_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc) ,nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    price_list_id: Mapped[int] = mapped_column(ForeignKey("pricelists.id"), nullable=False)
    payment_terms_id: Mapped[int] = mapped_column(ForeignKey("salespaymentterms.id"), nullable=False)
    billing_address: Mapped[str] = mapped_column(Text, nullable=False)
    shipping_address: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    created_by: Mapped[str] = mapped_column(default = "System", nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)

    lines: Mapped[List["SalesQuotationLine"]] = relationship("SalesQuotationLine", back_populates="header", cascade="all, delete-orphan")
    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    price_list: Mapped["PriceList"] = relationship("PriceList") #type: ignore
    sales_payment_term: Mapped["SalesPaymentTerm"] = relationship("SalesPaymentTerm") #type: ignore

class SalesQuotationLine(Base):
    __tablename__ = "salesquotationlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    quotation_id: Mapped[int] = mapped_column(ForeignKey("salesquotations.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12,4), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    discount_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=True)

    header: Mapped["SalesQuotation"] = relationship("SalesQuotation", back_populates="lines")
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore
