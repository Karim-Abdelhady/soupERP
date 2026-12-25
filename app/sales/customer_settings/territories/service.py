from app.sales.customer_settings.territories import repository
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.sales.customer_settings.territories.schemas import TerritoryCreate, TerritoryUpdate, Activation

def get_territories(db: Session):
    territories = repository.get_territories(db)
    if not territories:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No territories were found")
    return territories

def get_territory_by_id(db: Session, territory_id: int):
    territory = repository.get_territory_by_id(db, territory_id)
    if territory is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Territory ID is not found")
    return territory

def get_activated_territories(db: Session):
    territories = repository.get_territories(db)
    if not territories:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated territories were found")
    return territories

def create_territory(db: Session, new_territory: TerritoryCreate):
    existing_territory = repository.get_territory_by_name(db, new_territory.name)
    if existing_territory is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detdail = "Territory already exists")

    if new_territory.parent_territory_id is not None:
        parent_territory = repository.get_territory_by_id(db, new_territory.parent_territory_id)
        if parent_territory is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Parent Territory ID is not found")
        if not parent_territory.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Parent Territory ID is inactive")

    new_data = new_territory.model_dump(exclude_unset=True)
    return repository.create_territory(db, new_data)

def update_territory(db: Session, territory_id: int, update_territory: TerritoryUpdate):
    territory = repository.get_territory_by_id(db, territory_id)
    if territory is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Territory ID is not found")
    if not territory.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Territory ID is inactive")

    if update_territory.parent_territory_id is not None and update_territory.parent_territory_id == territory.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Territory cannot be a parent of itself")

    update_data = update_territory.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(territory, key, value)

    return repository.update_territory(db, territory)

def activate_territory(db: Session, territory_id: int, activation: Activation):
    territory = repository.get_territory_by_id(db, territory_id)
    if territory is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Territory ID is not found")

    if activation.is_active is not None:
        territory.is_active = activation.is_active

    return repository.activate_territory(db, territory)