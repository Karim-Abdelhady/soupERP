from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNPAID = "unpaid"
    PAID = "paid"
    PARTIALLY_PAID = "partially paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"
    CREDIT_NOTE_ISSUED = "credit note issued"