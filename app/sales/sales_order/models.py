from app.sales.sales_order.enums import Status
from decimal import Decimal
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, String, Numeric
from database.database import Base
from typing import List

class SalesOrder(Base):
    __tablename__ = "salesorders"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    price_list_id: Mapped[int] = mapped_column(ForeignKey("pricelists.id"), nullable=False)
    sales_quotation_id: Mapped[int] = mapped_column(ForeignKey("salesquotations.id"), nullable=True)
    order_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    delivery_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    payment_terms_id: Mapped[int] = mapped_column(ForeignKey("salespaymentterms.id"), nullable=False)
    billing_address: Mapped[str] = mapped_column(nullable=False)
    shipping_address: Mapped[str] = mapped_column(nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(default = "System", nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(default = None, nullable=True)

    lines: Mapped[List["SalesOrderLine"]] = relationship("SalesOrderLine", back_populates="header", cascade="all, delete-orphan")
    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    sales_quotation: Mapped["SalesQuotation"] = relationship("SalesQuotation") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    payment_terms: Mapped["SalesPaymentTerm"] = relationship("SalesPaymentTerm") #type: ignore

class SalesOrderLine(Base):
    __tablename__ = "salesorderlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    sales_order_id: Mapped[int] = mapped_column(ForeignKey("salesorders.id"), nullable=False)
    sales_quotation_line_id: Mapped[int] = mapped_column(ForeignKey("salesquotationlines.id"), nullable=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    discount_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=True)
    delivery_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_qty: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    invoiced_qty: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)

    header: Mapped["SalesOrder"] = relationship("SalesOrder", back_populates="lines")
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore
    sales_quotation_line: Mapped["SalesQuotationLine"] = relationship("SalesQuotationLine") #type: ignore