from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Text, ForeignKey
from database.database import Base
from typing import List

class CustomerGroup(Base):
    __tablename__ = "customergroups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    parent_group_id: Mapped[int] = mapped_column(ForeignKey("customergroups.id"), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(default = True, nullable=False)

    parent: Mapped["CustomerGroup"] = relationship("CustomerGroup", remote_side=[id], back_populates="children")
    children: Mapped[List["CustomerGroup"]] = relationship("CustomerGroup", back_populates="parent")