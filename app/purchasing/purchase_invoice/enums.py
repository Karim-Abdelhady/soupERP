from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PARTIALLY_PAID = "partially paid"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

class has_price_discrepancy(str, Enum):
    NONE = "none"
    FLAGGED = "flagged"

class has_quantity_discrepancy(str, Enum):
    NONE = "none"
    FLAGGED = "flagged"