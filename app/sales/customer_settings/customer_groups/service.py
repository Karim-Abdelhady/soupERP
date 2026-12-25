from sqlalchemy.orm import Session
from app.sales.customer_settings.customer_groups import repository
from fastapi import HTTPException, status
from app.sales.customer_settings.customer_groups.schemas import GroupCreate, GroupUpdate, Activation

def get_customer_groups(db: Session):
    groups = repository.get_customer_groups(db)
    if not groups:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No customer groups were found")
    return groups

def get_customer_group_by_id(db: Session, group_id: int):
    group = repository.get_customer_group_by_id(db, group_id)
    if group is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Group ID is not found")
    return group

def get_activated_customer_groups(db: Session):
    groups = repository.get_activated_customer_groups(db)
    if not groups:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated customer groups were found")
    return groups

def create_customer_group(db: Session, new_group: GroupCreate):
    existing_group = repository.get_customer_group_by_name(db, new_group.name)
    if existing_group is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer group already exists")

    if new_group.parent_group_id is not None:
        parent_group = repository.get_customer_group_by_id(db, new_group.parent_group_id)
        if parent_group is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Parent Customer Group ID is not found")
        if not parent_group.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Parent Customer Group ID is inactive")

    new_data = new_group.model_dump(exclude_unset=True)
    new_data["is_active"] = True
    return repository.create_customer_group(db, new_data)

def update_customer_group(db: Session, group_id: int, update_group: GroupUpdate):
    group = repository.get_customer_group_by_id(db, group_id)
    if group is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Group ID is not found")

    if not group.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer Group ID is inactive")

    if update_group.parent_group_id is not None and update_group.parent_group_id == group.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer group cannot be a parent of itself")
    update_data = update_group.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(group, key, value)

    return repository.update_customer_group(db, group)

def activate_customer_group(db: Session, group_id: int, activation: Activation):
    group = repository.get_customer_group_by_id(db, group_id)
    if group is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Group is not found")

    if activation.is_active is not None:
        group.is_active = activation.is_active

    return repository.activate_customer_group(db, group)