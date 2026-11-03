from typing import TYPE_CHECKING, List
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.gift import Gift
    from app.models.user_room import UserRoom


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(nullable=False)

    gifts: Mapped[List["Gift"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    room_associations: Mapped[List["UserRoom"]] = relationship(
        "UserRoom",
        back_populates="user",
        foreign_keys="UserRoom.user_id",
        cascade="all, delete-orphan",
    )