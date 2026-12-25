from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Numeric, Text, String, DateTime
from app.sales.price_lists.enums import PriceListType
from database.database import Base
from decimal import Decimal
from datetime import datetime, timezone
from typing import List

class PriceList(Base):
    __tablename__ = "pricelists"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey("currencies.id"), nullable=False)
    price_list_type: Mapped[PriceListType] = mapped_column(String(50), default = PriceListType.SELLING.value, nullable=False)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

    currency: Mapped["Currency"] = relationship("Currency") #type: ignore
    item_prices: Mapped[List["ItemPrice"]] = relationship("ItemPrice", back_populates="price_list", cascade = "all, delete-orphan")

class ItemPrice(Base):
    __tablename__ = "itemprices"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=False)
    price_list_id: Mapped[int] = mapped_column(ForeignKey("pricelists.id"), nullable=False)
    uom_id: Mapped[int] = mapped_column(ForeignKey("unitmeasures.id"), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(18,2), nullable=False)
    min_quantity: Mapped[Decimal] = mapped_column(Numeric(18,2), default = 0.00, nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)
    
    price_list: Mapped["PriceList"] = relationship("PriceList", back_populates="item_prices")
    item: Mapped["Item"] = relationship("Item") #type: ignore
    uom: Mapped["UnitOfMeasure"] = relationship("UnitOfMeasure") #type: ignore
