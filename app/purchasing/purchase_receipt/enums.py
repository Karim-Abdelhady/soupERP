from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    TO_BILL = "to bill"
    PARTIALLY_BILLED = "partially billed"
    BILLED = "billed"
    RETURNED = "returned"
    PARTIALLY_RETURNED = "partially returned"
    CANCELLED = "cancelled"