from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    SENT = "sent"
    REVISED = "revised"
    ORDERED = "ordered"
    PARTIALLY_ORDERED = "partially_ordered"
    EXPIRED = "expired"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    CANCELLED = "cancelled"