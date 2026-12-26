from enum import Enum

class RuleType(str, Enum):
    NONE = "none"
    PERCENTAGE_DISCOUNT = "percentage_discount"
    FIXED_AMOUNT_DISCOUNT = "fixed_amount_discount"
    FIXED_PRICE = "fixed_price"
    MARKUP_PERCENTAGE = "markup_percentage"
    MARKUP_AMOUNT = "markup_amount"