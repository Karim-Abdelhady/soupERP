from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from app.sales.sales_commissions.enums import CalculationBasis, SalesCommissionStatus

class PersonResponse(BaseModel):
    id: int
    employee_id: int
    name: str
    email: str
    is_active: bool

    class Config:
        from_attributes = True

class PersonCreate(BaseModel):
    employee_id: int
    name: str
    email: str

class PersonUpdate(BaseModel):
    employee_id: int | None = None
    name: str | None = None
    email: str | None = None

class STAResponse(BaseModel):
    id: int
    sales_person_id: int
    sales_order_id: int
    allocated_percentage: Decimal | None = None
    allocated_amount: Decimal | None = None

    class Config:
        from_attributes = True

class STACreate(BaseModel):
    sales_person_id: int
    sales_order_id: int
    allocated_percentage: Decimal | None = None
    allocated_amount: Decimal | None = None

class STAUpdate(BaseModel):
    sales_person_id: int | None = None
    sales_order_id: int | None = None
    allocated_percentage: Decimal | None = None

class RuleResponse(BaseModel):
    id: int
    rule_name: str
    calculation_basis: CalculationBasis
    commission_percentage: Decimal
    valid_from: datetime
    valid_until: datetime
    is_active: bool

    class Config:
        from_attributes = True

class RuleCreate(BaseModel):
    rule_name: str
    calculation_basis: CalculationBasis
    commission_percentage: Decimal
    valid_from: datetime
    valid_until: datetime

class RuleUpdate(BaseModel):
    rule_name: str | None = None
    calculation_basis: CalculationBasis | None = None
    commission_percentage: Decimal | None = None
    valid_from: datetime | None = None
    valid_to: datetime | None = None

class CommissionResponse(BaseModel):
    id: int
    sales_person_id: int
    commission_rule_id: int
    sales_order_id: int
    sales_team_allocation_id: int
    eligible_sales_amount: Decimal
    allocated_percentage: Decimal
    commission_base_amount: Decimal
    commission_percentage: Decimal
    commission_amount: Decimal
    status: SalesCommissionStatus
    paid_at: datetime | None = None
    approved_by: str | None = None
    approved_at: datetime | None = None

class ActivateSalesPerson(BaseModel):
    is_active: bool

class ActivateCommissionRule(BaseModel):
    is_active: bool