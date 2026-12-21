from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, String, Numeric
from decimal import Decimal
from app.purchasing.purchase_return.enums import Status
from database.database import Base
from datetime import datetime, timezone
from typing import List

class PurchaseReturn(Base):
    __tablename__ = "purchasereturns"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    purchase_receipt_id: Mapped[int] = mapped_column(ForeignKey("purchasereceipts.id"), nullable=True)
    purchase_invoice_id: Mapped[int] = mapped_column(ForeignKey("purchaseinvoices.id"), nullable=True)
    return_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)

    lines: Mapped[List["PurchaseReturnLine"]] = relationship("PurchaseReturnLine", back_populates="header", cascade="all, delete-orphan")
    supplier: Mapped["Supplier"] = relationship("Supplier") #type: ignore
    purchase_receipt: Mapped["PurchaseReceipt"] = relationship("PurchaseReceipt") #type: ignore
    purchase_invoice: Mapped["PurchaseInvoice"] = relationship("PurchaseInvoice") #type: ignore

class PurchaseReturnLine(Base):
    __tablename__ = "purchasereturnlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    purchase_return_id: Mapped[int] = mapped_column(ForeignKey("purchasereturns.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=True)
    purchase_receipt_line_id: Mapped[int] = mapped_column(ForeignKey("purchasereceiptlines.id"), nullable=True)
    purchase_invoice_line_id: Mapped[int] = mapped_column(ForeignKey("purchaseinvoicelines.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    batch_id: Mapped[int] = mapped_column(ForeignKey("itembatches.id"), nullable=True)
    serial_id: Mapped[int] = mapped_column(ForeignKey("serialnumbers.id"), nullable=True)

    header: Mapped["PurchaseReturn"] = relationship("PurchaseReturn", back_populates="lines")
    item: Mapped["Item"] = relationship("Item") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore
    purchase_receipt_line: Mapped["PurchaseReceiptLine"] = relationship("PurchaseReceiptLine") #type: ignore
    purchase_invoice_line: Mapped["PurchaseInvoiceLine"] = relationship("PurchaseInvoiceLine") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
    batch: Mapped["ItemBatch"] = relationship("ItemBatch") #type: ignore
    serial: Mapped["SerialNumber"] = relationship("SerialNumber") #type: ignore