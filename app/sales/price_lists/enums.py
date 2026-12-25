from enum import Enum

class PriceListType(str, Enum):
    SELLING = "selling"
    BUYING = "buying"