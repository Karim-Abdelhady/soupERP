from pydantic import BaseModel

class TerritoryResponse(BaseModel):
    id: int
    name: str
    parent_territory_id: int | None = None
    description: str | None = None
    is_active: bool

    class Config:
        from_attributes = True

class TerritoryCreate(BaseModel):
    name: str
    parent_territory_id: int | None = None
    description: str | None = None

class TerritoryUpdate(BaseModel):
    name: str | None = None
    parent_territory_id: int | None = None
    description: str | None = None

class Activation(BaseModel):
    is_active: bool | None = None