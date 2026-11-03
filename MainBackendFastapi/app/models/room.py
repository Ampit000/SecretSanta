from typing import TYPE_CHECKING, List
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user_room import UserRoom

class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(default="Waiting")

    user_associations: Mapped[List["UserRoom"]] = relationship(
        "UserRoom",
        back_populates="room",
        cascade="all, delete-orphan",
    )