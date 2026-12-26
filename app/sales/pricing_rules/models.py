from app.sales.pricing_rules.enums import RuleType
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Text, String, Numeric, DateTime
from database.database import Base
from decimal import Decimal
from datetime import datetime

class PricingRule(Base):
    __tablename__ = "pricingrules"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    rule_type: Mapped[RuleType] = mapped_column(String(50), default = RuleType.NONE.value, nullable=False)
    discount_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    fixed_price: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    min_quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    max_quantity: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)
    customer_group_id: Mapped[int] = mapped_column(ForeignKey("customergroups.id"), nullable=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), nullable=True)
    price_list_id: Mapped[int] = mapped_column(ForeignKey("pricelists.id"), nullable=True)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    priority: Mapped[int] = mapped_column(default = 0, nullable=False)
    is_active: Mapped[bool] = mapped_column(default= True, nullable=False)

    customer_group: Mapped["CustomerGroup"] = relationship("CustomerGroup") #type: ignore
    customer: Mapped["Customer"] = relationship("Customer") #type: ignore
    item: Mapped["Item"] = relationship("Item") #type: ignore
    price_list: Mapped["PriceList"] = relationship("PriceList") #type: ignore

