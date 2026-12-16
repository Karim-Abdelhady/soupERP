from fastapi import APIRouter, Depends
from app.purchasing.supplier_item import service
from app.purchasing.supplier_item.schemas import SupplierItemCreate, SupplierItemUpdate, Activation, SupplierItemResponse
from typing import List
from database.database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

@router.get("/supplieritems/", response_model = List[SupplierItemResponse], tags = ["Supplier Items and Purchasing History"])
def get_supplier_items(db: Session = Depends(get_db)):
    return service.get_supplier_items(db)

@router.get("/supplieritems/{si_id}/", response_model = SupplierItemResponse, tags = ["Supplier Items and Purchasing History"])
def get_supplier_item_by_id(si_id: int, db: Session = Depends(get_db)):
    return service.get_supplier_item_by_id(db, si_id)

@router.get("/supplieritems/suppliers/{supplier_id}", response_model=List[SupplierItemResponse], tags = ["Supplier Items and Purchasing History"])
def get_supplier_items_by_supplier_id(supplier_id: int, db: Session = Depends(get_db)):
    return service.get_supplier_items_by_supplier_id(db, supplier_id)

@router.get("/suppliersitems/items/{item_id}", response_model = List[SupplierItemResponse], tags = ["Supplier Items and Purchasing History"])
def get_supplier_items_by_item_id(item_id: int, db: Session = Depends(get_db)):
    return service.get_supplier_items_by_item_id(db, item_id)

@router.get("/suppliersitems/activated/", response_model=List[SupplierItemResponse], tags = ["Supplier Items and Purchasing History"])
def get_activated_supplier_items(db: Session = Depends(get_db)):
    return service.get_activated_supplier_items(db)

@router.post("/supplieritems/", response_model = SupplierItemResponse, tags = ["Supplier Items and Purchasing History"])
def create_supplier_item(new_supplier: SupplierItemCreate, db: Session = Depends(get_db)):
    return service.create_supplier_item(db, new_supplier)

@router.patch("/supplieritems/{si_id}", response_model = SupplierItemResponse, tags = ["Supplier Items and Purchasing History"])
def update_supplier_item(si_id: int, update_supplier: SupplierItemUpdate, db: Session = Depends(get_db)):
    return service.update_supplier_item(db, si_id, update_supplier)

@router.patch("/supplieritems/activate/{si_id}", response_model= Activation, tags = ["Supplier Items and Purchasing History"])
def activate_supplier_item(si_id: int, activate: Activation, db: Session = Depends(get_db)):
    return service.activate_supplier_item(db, si_id, activate)