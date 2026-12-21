from database.database import Base
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy import ForeignKey, DateTime, Numeric, Text, String
from datetime import datetime, timezone
from app.purchasing.purchase_invoice.enums import Status, has_price_discrepancy, has_quantity_discrepancy
from decimal import Decimal
from typing import List

class PurchaseInvoice(Base):
    __tablename__ = "purchaseinvoices"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    supplier_invoice_number: Mapped[str] = mapped_column(unique = True, nullable=False)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchaseorders.id"), nullable=True)
    purchase_receipt_id: Mapped[int] = mapped_column(ForeignKey("purchasereceipts.id"), nullable=True)
    payment_term_id: Mapped[int] = mapped_column(ForeignKey("paymentterms.id"), nullable=False)
    invoice_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    due_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    total_tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    outstanding_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    has_price_discrepancy_status: Mapped[has_price_discrepancy] = mapped_column(String(50), default = has_price_discrepancy.NONE.value, nullable=False)
    has_quantity_discrepancy_status: Mapped[has_quantity_discrepancy] = mapped_column(String(50), default = has_quantity_discrepancy.NONE.value, nullable=False)

    lines: Mapped[List["PurchaseInvoiceLine"]] = relationship("PurchaseInvoiceLine", back_populates="header", cascade="all, delete-orphan")
    supplier: Mapped["Supplier"] = relationship("Supplier") #type: ignore
    purchase_order: Mapped["PurchaseOrder"] = relationship("PurchaseOrder") #type: ignore
    purchase_receipt: Mapped["PurchaseReceipt"] = relationship("PurchaseReceipt") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    payment_term: Mapped["PaymentTerm"] = relationship("PaymentTerm") #type: ignore

class PurchaseInvoiceLine(Base):
    __tablename__ = "purchaseinvoicelines"

    id: Mapped[int] = mapped_column(primary_key=True)
    purchase_invoice_id: Mapped[int] = mapped_column(ForeignKey("purchaseinvoices.id"), nullable=False)
    purchase_order_line_id: Mapped[int] = mapped_column(ForeignKey("purchaseorderlines.id"), nullable=True)
    purchase_receipt_line_id: Mapped[int] = mapped_column(ForeignKey("purchasereceiptlines.id"), nullable=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    discount_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    has_price_discrepancy_status: Mapped[has_price_discrepancy] = mapped_column(String(50), default=has_price_discrepancy.NONE.value, nullable=False)
    po_variance_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    pr_variance_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    has_quantity_discrepancy_status: Mapped[has_quantity_discrepancy] = mapped_column(String(50), default = has_quantity_discrepancy.NONE.value, nullable=False)
    po_quantity_difference_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    pr_quantity_difference_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    returned_qty: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)

    header: Mapped["PurchaseInvoice"] = relationship("PurchaseInvoice", back_populates="lines")
    purchase_order_line: Mapped["PurchaseOrderLine"] = relationship("PurchaseOrderLine") #type: ignore
    purchase_receipt_line: Mapped["PurchaseReceiptLine"] = relationship("PurchaseReceiptLine") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore