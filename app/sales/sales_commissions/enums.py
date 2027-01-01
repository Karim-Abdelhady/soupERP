from enum import Enum

class CalculationBasis(str, Enum):
    NET_TOTAL = "net sales amount"
    GROSS_PROFIT = "gross profit"
    COLLECTED_AMOUNT = "collected amount"

class SalesCommissionStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    PAID = "paid"
    REVERSED = "reversed"