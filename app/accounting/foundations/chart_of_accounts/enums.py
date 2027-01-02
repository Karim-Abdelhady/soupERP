from enum import Enum

class RootType(str, Enum):
    NONE = "none"
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"
    REVENUE = "revenue"
    EXPENSE = "expense"

class AccountType(str, Enum):
    NONE = "none"
    BANK = "bank"
    CASH = "cash"
    RECEIVABLE = "receivable"
    PAYABLE = "payable"
    STOCK = "stock"
    TAX = "tax"
    FIXED_ASSET = "fixed asset"
    ACCUMULATED_DEPRECIATION = "accumulated depreciation"
    DEPRECIATION = "depreciation"
    COGS = "cost of goods sold"
    ROUND_OFF = "round off"

class NormalBalance(str, Enum):
    CREDIT = "credit"
    DEBIT = "debit"