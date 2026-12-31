from enum import Enum

class Status(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    CANCELLED = "cancelled"

class PartyType(str,Enum):
    CUSTOMER = "customer"
    SUPPLIER = "supplier"

class PaymentType(str, Enum):
    RECEIVE = "receive"
    PAY = "pay"

class InvoiceType(str, Enum):
    SALES_INVOICE = "sales invoice"
    PURCHASE_INVOICE = "purchase invoice"