from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    SUBMIT = "submit"
    CANCELLED = "cancelled"