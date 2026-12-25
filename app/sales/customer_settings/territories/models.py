from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Text
from database.database import Base
from typing import List

class Territory(Base):
    __tablename__ = "territories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    parent_territory_id: Mapped[int] = mapped_column(ForeignKey("territories.id"), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

    parent: Mapped["Territory"] = relationship("Territory", remote_side=[id], back_populates="children")
    children: Mapped[List["Territory"]] = relationship("Territory", back_populates="parent")