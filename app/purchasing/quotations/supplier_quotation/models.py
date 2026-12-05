from database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey, String, Text, Numeric
from datetime import datetime, timezone
from app.purchasing.quotations.supplier_quotation.enums import Status
from decimal import Decimal
from typing import List

class SupplierQuotation(Base):
    __tablename__ = "supplierquotations"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    rfq_id: Mapped[int] = mapped_column(ForeignKey("requestquotations.id"), nullable=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    quotation_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    payment_terms_id: Mapped[int] = mapped_column(ForeignKey("paymentterms.id"), nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    total_discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    total_tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)

    request_for_quotation: Mapped["RequestForQuotation"] = relationship("RequestForQuotation") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    payment_term: Mapped["PaymentTerm"] = relationship("PaymentTerm") #type: ignore
    lines: Mapped[List["SupplierQuotationLine"]] = relationship("SupplierQuotationLine", back_populates="header", cascade="all, delete-orphan")
    supplier: Mapped["Supplier"] = relationship("Supplier") #type: ignore

class SupplierQuotationLine(Base):
    __tablename__ = "supplierquotationlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    supplier_quotation_id: Mapped[int] = mapped_column(ForeignKey("supplierquotations.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    supplier_item_code: Mapped[str] = mapped_column(nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    ordered_qty: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=Decimal("0.00"), nullable=False)
    discount_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    delivery_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    header: Mapped["SupplierQuotation"] = relationship("SupplierQuotation", back_populates="lines")
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore