from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.sales.price_lists import repository
from app.sales.price_lists.schemas import ListCreate, ListUpdate, PriceCreate, PriceUpdate, ActivatePrice, ActivateList
from app.systemadministration.currencies import repository as currRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as uomRepository
from decimal import Decimal
from datetime import datetime, timezone

def get_price_lists(db: Session):
    lists = repository.get_price_lists(db)
    if not lists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Price Lists were found")
    return lists

def get_price_list_by_id(db: Session, list_id: int):
    list = repository.get_price_list_by_id(db, list_id)
    if list is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
    return list

def get_activated_price_lists(db: Session):
    lists = repository.get_activated_price_lists(db)
    if not lists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated price lists were found")
    return lists

def get_item_prices(db: Session):
    prices = repository.get_item_prices(db)
    if not prices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Item Prices were found")
    return prices

def get_item_price_by_id(db: Session, price_id: int):
    price = repository.get_item_price_by_id(db, price_id)
    if price is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item Price ID is not found")
    return price

def get_item_prices_by_item_id(db: Session, item_id: int):
    prices = repository.get_item_prices_by_item_id(db, item_id)
    if not prices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID does not have a Item Price")
    return prices

def get_activated_item_prices(db: Session):
    prices = repository.get_activated_item_prices(db)
    if not prices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated price lists were found")
    return prices

def create_price_list(db: Session, new_list: ListCreate):
    existing_list = repository.get_price_list_by_name(db, new_list.name)
    if existing_list is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List with this name already exists")

    currency = currRepository.get_currency_by_id(db, new_list.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    new_data = new_list.model_dump(exclude_unset=True)
    new_data["is_active"] = True
    return repository.create_price_list(db, new_data)

def create_item_price(db: Session, new_price: PriceCreate):
    item = itemRepository.get_item_by_id(db, new_price.item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
    if not item.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    price_list = repository.get_price_list_by_id(db, new_price.price_list_id)
    if price_list is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
    if not price_list.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    uom = uomRepository.get_uom_by_id(db, new_price.uom_id)
    if uom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
    if not uom.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

    if new_price.price < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price cannot be negative")

    if new_price.min_quantity < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimum quantity to be ordered cannot be negative")

    new_data = new_price.model_dump(exclude_unset=True)
    current_date = datetime.now(timezone.utc).date()
    if new_price.valid_until.date() < current_date:
        new_data["is_active"] = False
    else:
        new_data["is_active"] = True
    return repository.create_item_price(db, new_data)

def update_price_list(db: Session, list_id: int, update_list: ListUpdate):
    list = repository.get_price_list_by_id(db, list_id)
    if list is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
    if not list.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    currency = currRepository.get_currency_by_id(db, list.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    update_data = update_list.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(list, key, value)

    return repository.update_price_list(db, list)

def update_item_price(db: Session, price_id: int, update_price: PriceUpdate):
    price = repository.get_item_price_by_id(db, price_id)
    if price is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item Price ID is not found")
    if not price.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item Price ID is inactive")

    update_data = update_price.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(price, key, value)

    price_list = repository.get_price_list_by_id(db, price.price_list_id)
    if price_list is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
    if not price_list.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    uom = uomRepository.get_uom_by_id(db, price.uom_id)
    if uom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
    if not uom.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

    if price.price < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price cannot be negative")

    if price.min_quantity < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimum quantity to be ordered cannot be negative")

    current_date = datetime.now(timezone.utc).date()
    if price.valid_until.date() < current_date:
        price.is_active = False
    else:
        price.is_active = True

    return repository.update_item_price(db, price)

def activate_price_list(db: Session, list_id: int, activate: ActivateList):
    list = repository.get_price_list_by_id(db, list_id)
    if list is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")

    if activate.is_active is not None:
        list.is_active = activate.is_active

    return repository.activate_price_list(db, list)

def activate_item_price(db: Session, price_id: int, activate: ActivatePrice):
    price = repository.get_item_price_by_id(db, price_id)
    if price is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item Price ID is not found")

    if activate.is_active is not None:
        price.is_active = activate.is_active

    return repository.activate_item_price(db, price)