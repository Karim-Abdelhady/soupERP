from pydantic import BaseModel

class GroupResponse(BaseModel):
    id: int
    name: str
    parent_group_id: int | None = None
    description: str | None = None
    is_active: bool

    class Config:
        from_attributes = True

class GroupCreate(BaseModel):
    name: str
    parent_group_id: int | None = None
    description: str | None = None

class GroupUpdate(BaseModel):
    name: str | None = None
    parent_group_id: int | None = None
    description: str | None = None

class Activation(BaseModel):
    is_active: bool | None = None