from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, String, Numeric
from app.sales.sales_commissions.enums import CalculationBasis, SalesCommissionStatus
from database.database import Base
from decimal import Decimal
from typing import List
from datetime import datetime, timezone

class SalesPerson(Base):
    __tablename__ = "salespersons"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique = True, nullable=False)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

    employee: Mapped["Employee"] = relationship("Employee") #type: ignore
    sales_team_allocations: Mapped[List["SalesTeamAllocation"]] = relationship("SalesTeamAllocation", back_populates="sales_person", cascade="all, delete-orphan")

class SalesTeamAllocation(Base):
    __tablename__ = "salesteamallocations"

    id: Mapped[int] = mapped_column(primary_key=True)
    sales_person_id: Mapped[int] = mapped_column(ForeignKey("salespersons.id"), nullable=False)
    sales_order_id: Mapped[int] = mapped_column(ForeignKey("salesorders.id"), nullable=False)
    allocated_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=True)
    allocated_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=True)

    sales_person: Mapped["SalesPerson"] = relationship("SalesPerson", back_populates="sales_team_allocations")
    sales_order: Mapped["SalesOrder"] = relationship("SalesOrder") #type: ignore

class CommissionRule(Base):
    __tablename__ = "commissionrules"

    id: Mapped[int] = mapped_column(primary_key=True)
    rule_name: Mapped[str] = mapped_column(unique = True, nullable=False)
    calculation_basis: Mapped[CalculationBasis] = mapped_column(String(50), default = CalculationBasis.NET_TOTAL.value, nullable=False)
    commission_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda: datetime.now(timezone.utc), nullable=False)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

class SalesCommission(Base):
    __tablename__ = "salescommissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    sales_person_id: Mapped[int] = mapped_column(nullable=False)
    commission_rule_id: Mapped[int] = mapped_column(nullable=False)
    sales_order_id: Mapped[int] = mapped_column(nullable=False)
    sales_team_allocation_id: Mapped[int] = mapped_column(nullable=False)
    eligible_sales_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    allocated_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    commission_base_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    commission_percentage: Mapped[Decimal] = mapped_column(Numeric(5,2), nullable=False)
    commission_amount: Mapped[Decimal] = mapped_column(Numeric(18,4), nullable=False)
    status: Mapped[SalesCommissionStatus] = mapped_column(String(50), default = SalesCommissionStatus.PENDING.value, nullable=False)
    paid_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = None, nullable=True)
    approved_by: Mapped[str] = mapped_column(nullable=True)
    approved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default = None, nullable=True)