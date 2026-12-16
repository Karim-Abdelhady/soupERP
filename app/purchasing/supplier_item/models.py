from sqlalchemy.orm import Session, Mapped, mapped_column, relationship
from sqlalchemy import Numeric, ForeignKey, Text, DateTime
from database.database import Base
from decimal import Decimal
from datetime import datetime, timezone

class SupplierItem(Base):
    __tablename__ = "supplieritems"

    id: Mapped[int] = mapped_column(primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    supplier_item_code: Mapped[str] = mapped_column(Text, nullable=False)
    supplier_item_name: Mapped[str] = mapped_column(Text, nullable=False)
    purchase_uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    minimum_order_qty: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    lead_time_days: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_purchase_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

    supplier: Mapped["Supplier"] = relationship("Supplier") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
    