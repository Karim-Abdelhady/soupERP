from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Text, String, Numeric, DateTime
from datetime import datetime, timezone
from decimal import Decimal
from app.sales.returns.sales_return.enums import ReturnStatus, ReturnCondition
from typing import List
from database.database import Base

class SalesReturn(Base):
    __tablename__ = "salesreturns"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    delivery_note_id: Mapped[int] = mapped_column(ForeignKey("deliverynotes.id"), nullable=False)
    sales_invoice_id: Mapped[int] = mapped_column(ForeignKey("salesinvoices.id"), nullable=True)
    return_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    status: Mapped[ReturnStatus] = mapped_column(String(50), default = ReturnStatus.DRAFT.value, nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(default = "System", nullable=False)

    lines: Mapped[List["SalesReturnLine"]] = relationship("SalesReturnLine", back_populates="header", cascade="all, delete-orphan")
    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    delivery_note: Mapped["DeliveryNote"] = relationship("DeliveryNote") #type: ignore
    sales_invoice: Mapped["SalesInvoice"] = relationship("SalesInvoice") #type: ignore
    warehouse: Mapped["Warehouse"] = relationship("Warehouse") #type: ignore

class SalesReturnLine(Base):
    __tablename__ = "salesreturnlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    sales_return_id: Mapped[int] = mapped_column(ForeignKey("salesreturns.id"), nullable=False)
    delivery_note_line_id: Mapped[int] = mapped_column(ForeignKey("deliverynotelines.id"), nullable=False)
    sales_invoice_line_id: Mapped[int] = mapped_column(ForeignKey("salesinvoicelines.id"), nullable=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=True)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    stock_quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    condition: Mapped[ReturnCondition] = mapped_column(String(50), default = ReturnCondition.GOOD.value, nullable=False)
    batch_id: Mapped[int] = mapped_column(ForeignKey("itembatches.id"), nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=True)

    header: Mapped["SalesReturn"] = relationship("SalesReturn", back_populates="lines")
    delivery_note_line: Mapped["DeliveryNoteLine"] = relationship("DeliveryNoteLine") #type: ignore
    sales_invoice_line: Mapped["SalesInvoiceLine"] = relationship("SalesInvoiceLine") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
    batch: Mapped["ItemBatch"] = relationship("ItemBatch") #type: ignore