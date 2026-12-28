from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    TO_BILL = "to bill"
    PARTIALLY_BILLED = "partially billed"
    COMPLETED = "completed"
    RETURN = "return"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class DeliveryStatus(str, Enum):
    WAITING = "waiting"
    SENT = "sent"
    PARTIALLY_DELIVERED = "partially delievred"
    DELIVERED = "delivered"
    RETURNED = "returned"
    CANCELLED = "cancelled"