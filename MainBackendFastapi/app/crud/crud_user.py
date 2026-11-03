from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.user_room import UserRoom
from app.models.room import Room

class CRUDUser:
    def get(self, db: Session, user_id: int) -> Optional[User]:
        stmt = select(User).where(User.id == user_id)
        return db.scalar(stmt)

    def get_by_room(self, db: Session, room_id: int) -> List[User]:
        stmt = (
            select(User)
            .join(UserRoom, UserRoom.user_id == User.id)
            .where(UserRoom.room_id == room_id)
        )
        return list(db.scalars(stmt).all())

    def get_my_recipient(self, db: Session, user_id: int, room_id: int) -> Optional[User]:
        room = db.scalar(select(Room).where(Room.id == room_id))
        if not room or room.status == "Waiting":
            return None

        stmt = select(UserRoom).where(
            UserRoom.user_id == user_id,
            UserRoom.room_id == room_id
        )
        user_room = db.scalar(stmt)

        if not user_room or not user_room.recipient_id:
            return None

        return db.scalar(select(User).where(User.id == user_room.recipient_id))
    def create(self, db: Session, name: str) -> User:
        user = User(name=name)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

crud_user = CRUDUser()