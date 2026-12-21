from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.purchasing.supplier_item import repository
from fastapi import HTTPException, status
from app.purchasing.supplier_item.schemas import SupplierItemCreate, SupplierItemUpdate, Activation
from app.systemadministration.suppliers import repository as SuppRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as uomRepository
from decimal import Decimal


def get_supplier_items(db: Session):
    supplier_items = repository.get_supplier_items(db)
    if not supplier_items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No supplier items were found")
    return supplier_items

def get_supplier_item_by_id(db: Session, si_id: int):
    supplier_item = repository.get_supplier_item_by_id(db, si_id)
    if supplier_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Item ID is not found")
    return supplier_item

def get_supplier_items_by_supplier_id(db: Session, supplier_id: int):
    supplier_items = repository.get_supplier_items_by_supplier_id(db, supplier_id)
    if not supplier_items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")
    return supplier_items

def get_supplier_items_by_item_id(db: Session, item_id: int):
    supplier_items = repository.get_supplier_items_by_item_id(db, item_id)
    if not supplier_items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
    return supplier_items

def get_activated_supplier_items(db: Session):
    supplier_items = repository.get_activated_supplier_items(db)
    if not supplier_items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated supplier items were found")
    return supplier_items

def create_supplier_item(db: Session, new_supplier: SupplierItemCreate):
    supplier = SuppRepository.get_supplier_by_supplier_id(db, new_supplier.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")

    item = itemRepository.get_item_by_id(db, new_supplier.item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
    if not item.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    uom = uomRepository.get_uom_by_id(db, new_supplier.purchase_uom_id)
    if uom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
    if not uom.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

    if new_supplier.conversion_factor <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor must be positive")

    if new_supplier.minimum_order_qty <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimum order quantity must be positive")

    if new_supplier.last_purchase_price is not None and new_supplier.last_purchase_price < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Last Purchase Price cannot be negative")

    current_date = datetime.now(timezone.utc).date()
    if new_supplier.lead_time_days.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Lead time days can't be in the past")

    new_data = {
        "supplier_id": new_supplier.supplier_id,
        "item_id": new_supplier.item_id,
        "supplier_item_code": new_supplier.supplier_item_code,
        "supplier_item_name": new_supplier.supplier_item_name,
        "purchase_uom_id": new_supplier.purchase_uom_id,
        "conversion_factor": new_supplier.conversion_factor,
        "minimum_order_qty": new_supplier.minimum_order_qty,
        "lead_time_days": new_supplier.lead_time_days,
        "last_purchase_price": new_supplier.last_purchase_price,
        "is_active": True
    }

    return repository.create_supplier_item(db, new_data)

def update_supplier_item(db: Session, supplier_item_id: int, update_supplier: SupplierItemUpdate):
    supp_item = repository.get_supplier_item_by_id(db, supplier_item_id)
    if supp_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Item ID is not found")

    if not supp_item.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier Item ID is inactive")

    update_data = update_supplier.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(supp_item, key, value)

    if supp_item.supplier_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier ID is required")
    supplier = SuppRepository.get_supplier_by_supplier_id(db, supp_item.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")

    if supp_item.item_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is required")
    item = itemRepository.get_item_by_id(db, supp_item.item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "item ID is not found")
    if not item.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    if supp_item.purchase_uom_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is required")
    uom = uomRepository.get_uom_by_id(db, supp_item.purchase_uom_id)
    if uom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
    if not uom.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

    if supp_item.conversion_factor is None or Decimal(supp_item.conversion_factor) <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor must be positive")

    if supp_item.minimum_order_qty is None or Decimal(supp_item.minimum_order_qty) <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimum order quantity must be positive")

    if supp_item.last_purchase_price is not None and Decimal(supp_item.last_purchase_price) < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Last Purchase Price must be positive")

    if supp_item.lead_time_days is not None:
        current_date = datetime.now(timezone.utc).date()
        lead_time_date = supp_item.lead_time_days.date() if isinstance(supp_item.lead_time_days, datetime) else supp_item.lead_time_days
        if lead_time_date < current_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Lead time date cannot be in the past")
    return repository.update_supplier_item(db, supp_item)

def activate_supplier_item(db: Session, supplier_item_id: int, activation: Activation):
    supp_item = repository.get_supplier_item_by_id(db, supplier_item_id)
    if supp_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Item ID is not found")

    if activation.is_active is not None:
        supp_item.is_active = activation.is_active

    return repository.activate_supplier_item(db, supp_item)
