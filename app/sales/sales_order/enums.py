from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "SUBMITTED"
    IN_PROGRESS = "in progress"
    PARTIAL = "partial shipped/billed"
    FULFILLED = "fulfilled"
    PARTIALLY_INVOICED = "partially invoiced"
    INVOICE = "invoiced"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
