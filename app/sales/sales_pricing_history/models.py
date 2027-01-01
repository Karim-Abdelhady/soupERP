from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, Numeric, ForeignKey
from decimal import Decimal
from datetime import datetime, timezone
from database.database import Base

class CustomerItemPrice(Base):
    __tablename__ = "customeritemprices"

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    min_quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), default = 1, nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore