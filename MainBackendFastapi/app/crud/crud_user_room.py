from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.user_room import UserRoom
from app.models.user import User
from app.models.room import Room


class RoomMembershipConflict(Exception):
    pass

class CRUDUserRoom:
    def get_by_user_and_room(self, db: Session, user_id: int, room_id: int) -> Optional[UserRoom]:
        stmt = select(UserRoom).where(
            UserRoom.user_id == user_id,
            UserRoom.room_id == room_id
        )
        return db.scalar(stmt)

    def ensure_single_room(self, db: Session, user_id: int, room_id: int | None = None) -> None:
        """Сериализует создание/вступление пользователя и запрещает второе членство."""
        user = db.query(User).filter(User.id == user_id).with_for_update().first()
        if not user:
            raise ValueError("Пользователь не найден")

        memberships = (
            db.query(UserRoom, Room)
            .join(Room, Room.id == UserRoom.room_id)
            .filter(UserRoom.user_id == user_id)
            .order_by(UserRoom.id)
            .all()
        )
        existing = next(
            ((membership, room) for membership, room in memberships
             if room_id is None or membership.room_id != room_id),
            None,
        )
        if existing:
            _, room = existing
            raise RoomMembershipConflict(
                f"Вы уже состоите в комнате «{room.name}». Можно состоять только в одной комнате."
            )

    def add_user(self, db: Session, room_id: int, user_id: int) -> UserRoom:
        existing = self.get_by_user_and_room(db, user_id=user_id, room_id=room_id)
        if existing:
            return existing

        self.ensure_single_room(db, user_id=user_id, room_id=room_id)
        existing = self.get_by_user_and_room(db, user_id=user_id, room_id=room_id)
        if existing:
            return existing

        user_room = UserRoom(room_id=room_id, user_id=user_id)
        db.add(user_room)
        db.commit()
        db.refresh(user_room)
        return user_room

crud_user_room = CRUDUserRoom()
