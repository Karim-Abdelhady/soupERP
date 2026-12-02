from database.database import Base
from datetime import datetime, timezone
from app.purchasing.purchase_order.enums import Status
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey, Text, String, Numeric
from decimal import Decimal
from typing import List

class PurchaseOrder(Base):
    __tablename__ = "purchaseorders"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    supplier_quotation_id: Mapped[int] = mapped_column(ForeignKey("supplierquotations.id"), nullable=True)
    material_request_id: Mapped[int] = mapped_column(ForeignKey("materialrequests.id"), nullable=True)
    order_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    schedule_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    payment_terms_id: Mapped[int] = mapped_column(ForeignKey("paymentterms.id"), nullable=False)
    billing_address: Mapped[str] = mapped_column(Text, nullable=False)
    shipping_address: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    total_discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    total_tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)

    supplier: Mapped["Supplier"] = relationship("Supplier") #type: ignore
    supplier_quotation: Mapped["SupplierQuotation"] = relationship("SupplierQuotation") #type: ignore
    material_request: Mapped["MaterialRequest"] = relationship("MaterialRequest") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    payment_term: Mapped["PaymentTerm"] = relationship("PaymentTerm") #type: ignore
    lines: Mapped[List["PurchaseOrderLine"]] = relationship("PurchaseOrderLine", back_populates="header", cascade="all, delete-orphan")

class PurchaseOrderLine(Base):
    __tablename__ = "purchaseorderlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchaseorders.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    discount_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    expected_delivery_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    received_qty: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)
    invoiced_qty: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)
    cancelled_qty: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)

    header: Mapped["PurchaseOrder"] = relationship("PurchaseOrder", back_populates="lines")
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore