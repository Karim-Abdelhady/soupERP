from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    OPEN = "open"
    RECEIVED = "received" #to bill
    PARTIAL_RECEIVED = "partially received"
    PARTIAL_BILLED = "partially billed"
    COMPLETED = "completed" #received and invoiced
    CANCELLED = "cancelled"