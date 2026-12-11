from database.database import Base
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, String, Text, Numeric
from app.purchasing.purchase_receipt.enums import Status
from typing import List
from decimal import Decimal

class PurchaseReceipt(Base):
    __tablename__ = "purchasereceipts"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchaseorders.id"), nullable=True)
    receipt_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    set_warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=True)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)

    purchase_order: Mapped["PurchaseOrder"] = relationship("PurchaseOrder") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore
    lines: Mapped[List["PurchaseReceiptLine"]] = relationship("PurchaseReceiptLine", back_populates="header", cascade="all, delete-orphan")

class PurchaseReceiptLine(Base):
    __tablename__ = "purchasereceiptlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    purchase_receipt_id: Mapped[int] = mapped_column(ForeignKey("purchasereceipts.id"), nullable=False)
    purchase_order_lines_id: Mapped[int] = mapped_column(ForeignKey("purchaseorderlines.id"), nullable=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(18,2))
    received_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    rejected_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), default = 0.00, nullable=False)
    accepted_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)
    invoiced_qty: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)
    returned_qty: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("itembatches.id"), nullable=True)
    serial_id: Mapped[int] = mapped_column(ForeignKey("serialnumbers.id"), nullable=True)

    header: Mapped["PurchaseReceipt"] = relationship("PurchaseReceipt", back_populates="lines")
    order_lines: Mapped["PurchaseOrderLine"] = relationship("PurchaseOrderLine") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type:ignore
    batch: Mapped["ItemBatch"] = relationship("ItemBatch") #type: ignore
    serial: Mapped["SerialNumber"] = relationship("SerialNumber") #type: ignore