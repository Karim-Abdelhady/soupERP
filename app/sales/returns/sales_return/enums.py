from enum import Enum

class ReturnStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    CANCELLED = "cancelled"

class ReturnCondition(str, Enum):
    GOOD = "good"
    DAMAGED = "damaged"
    UNUSED = "unused"
    OPEN_BOX = "open-box"
    EXPIRED = "expired"
    NEAR_EXPIRE = "near-expiry"
    MISSING_PARTS = "missing parts"
    TOTAL_LOSS = "total loss"