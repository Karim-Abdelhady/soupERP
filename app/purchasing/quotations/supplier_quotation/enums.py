from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PARTIAL = "partially ordered"
    ORDERED = "ordered"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
