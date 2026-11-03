from typing import Optional, TYPE_CHECKING
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.room import Room
    from app.models.gift import Gift

class UserRoom(Base):
    __tablename__ = "user_rooms"

    __table_args__ = (
        UniqueConstraint("user_id", "room_id", name="uq_user_room"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="CASCADE"))
    gift_id: Mapped[Optional[int]] = mapped_column(ForeignKey("gifts.id", ondelete="SET NULL"), nullable=True)

    recipient_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    user: Mapped["User"] = relationship(foreign_keys=[user_id], back_populates="room_associations")
    room: Mapped["Room"] = relationship(back_populates="user_associations")
    gift: Mapped[Optional["Gift"]] = relationship(back_populates="user_rooms")
    recipient: Mapped[Optional["User"]] = relationship(foreign_keys=[recipient_id])