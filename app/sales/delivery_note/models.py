from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, Numeric, Text, String, ForeignKey
from decimal import Decimal
from datetime import datetime, timezone
from app.sales.delivery_note.enums import Status, DeliveryStatus
from typing import List
from database.database import Base

class DeliveryNote(Base):
    __tablename__ = "deliverynotes"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    sales_order_id: Mapped[int] = mapped_column(ForeignKey("salesorders.id"), nullable=True)
    delivery_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    shipping_address: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Status] = mapped_column(String(50), default = Status.DRAFT.value, nullable=False)
    delivery_status: Mapped[DeliveryStatus] = mapped_column(String(50), default = DeliveryStatus.WAITING.value, nullable=False)
    carrier_name: Mapped[str] = mapped_column(Text, nullable=True)
    tracking_number: Mapped[str] = mapped_column(Text, nullable=True)
    vehicle_number: Mapped[str] = mapped_column(Text, nullable=True)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(default = "System", nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    lines: Mapped[List["DeliveryNoteLine"]] = relationship("DeliveryNoteLine", back_populates="header", cascade="all, delete-orphan")
    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    sales_order: Mapped["SalesOrder"] = relationship("SalesOrder") #type: ignore

class DeliveryNoteLine(Base):
    __tablename__ = "deliverynotelines"

    id: Mapped[int] = mapped_column(primary_key=True)
    delivery_note_id: Mapped[int] = mapped_column(ForeignKey("deliverynotes.id"), nullable=False)
    sales_order_line_id: Mapped[int] = mapped_column(ForeignKey("salesorderlines.id"), nullable=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    batch_id: Mapped[int] = mapped_column(ForeignKey("itembatches.id"), nullable=True)
    serial_id: Mapped[int] = mapped_column(ForeignKey("serialnumbers.id"), nullable=True)
    rejected_qty: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)

    header: Mapped["DeliveryNote"] = relationship("DeliveryNote", back_populates="lines")
    sales_order_line: Mapped["SalesOrderLine"] = relationship("SalesOrderLine") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
    batch: Mapped["ItemBatch"] = relationship("ItemBatch") #type: ignore
    serial: Mapped["SerialNumber"] = relationship("SerialNumber") #type: ignore

