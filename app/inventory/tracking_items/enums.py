from enum import Enum

class BatchStatus(str, Enum):
    ACTIVE = "active"
    ISSUED = "issued"
    QUARANTINED = "quarantined"
    EXPIRED = "expired"
    SOLD = "sold"

class SerialStatus(str, Enum):
    ACTIVE = "active"
    IDLE = "idle"
    INSTOCK = "in stock"
    EXPIRED = "expired"
    SOLD = "sold"

    def __str__(self) -> str:
        return self.value