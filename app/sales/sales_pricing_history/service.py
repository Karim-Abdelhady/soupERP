from fastapi import HTTPException, status
from app.sales.sales_pricing_history import repository
from app.systemadministration.customers import repository as customerRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.currencies import repository as currencyRepository
from app.systemadministration.uom import repository as uomRepository
from sqlalchemy.orm import Session
from app.sales.sales_pricing_history.schemas import CIPCreate, CIPResponse, CIPUpdate, Activation
from decimal import Decimal

def get_customer_item_prices(db: Session):
    prices = repository.get_customer_item_prices(db)
    if not prices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Customer Item Prices were found")
    return prices

def get_customer_item_price_by_id(db: Session, price_id: int):
    price = repository.get_customer_item_price_by_id(db, price_id)
    if price is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Item Price ID is not found")
    return price

def get_customer_item_prices_by_customer_id(db: Session, customer_id: int):
    prices = repository.get_customer_item_prices_by_customer_id(db, customer_id)
    if not prices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID does not have Customer Item Price")
    return prices

def get_customer_item_prices_by_item_id(db: Session, item_id: int):
    prices = repository.get_customer_item_prices_by_item_id(db, item_id)
    if not prices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not linked with Customer Item Price")
    return prices

def get_activated_item_prices(db: Session):
    prices = repository.get_activated_item_prices(db)
    if not prices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated item prices were found")
    return prices

def create_customer_item_price(db: Session, new_cip: CIPCreate):
    customer = customerRepository.get_customer_profile_by_id(db, new_cip.customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    item = itemRepository.get_item_by_id(db, new_cip.item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
    if not item.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    currency = currencyRepository.get_currency_by_id(db, new_cip.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    uom = uomRepository.get_uom_by_id(db, new_cip.uom_id)
    if uom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
    if not uom.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

    if new_cip.unit_price <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price must be positive")

    if new_cip.min_quantity < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimum quantity cannot be negative")

    if new_cip.valid_until is not None:
        if new_cip.valid_until.date() <= new_cip.valid_from.date():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid until date cannot be before valid from date")

    new_data = {
        "customer_id": new_cip.customer_id,
        "item_id": new_cip.item_id,
        "currency_id": new_cip.currency_id,
        "uom_id": new_cip.uom_id,
        "unit_price": new_cip.unit_price,
        "min_quantity": new_cip.min_quantity,
        "valid_from": new_cip.valid_from,
        "valid_until": new_cip.valid_until,
        "is_active": True
    }
    return repository.create_customer_item_price(db, new_data)

def update_customer_item_price(db: Session, price_id: int, update_cip: CIPUpdate):

    price = repository.get_customer_item_price_by_id(db, price_id)
    if price is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Item Price ID is not found")

    if not price.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer Item Price ID is inactive")

    if price.customer_id is not None:
        customer = customerRepository.get_customer_profile_by_id(db, price.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if price.item_id is not None:
        item = itemRepository.get_item_by_id(db, price.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    if price.currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, price.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    if price.uom_id is not None:
        uom = uomRepository.get_uom_by_id(db, price.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

    if price.unit_price <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price must be positive")

    if price.min_quantity < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimum quantity can not be negative")

    if price.valid_until is not None:
        if price.valid_until.date() < price.valid_from.date():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid until date can not be before valid from date")

    update_data = update_cip.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(price, key, value)

    return repository.update_customer_item_price(db, price)

def activate_customer_item_price(db: Session, price_id: int, activate: Activation):
    price = repository.get_customer_item_price_by_id(db, price_id)
    if price is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Item Price ID is not found")

    if activate.is_active is not None:
        price.is_active = activate.is_active

    return repository.activate_customer_item_price(db, price)