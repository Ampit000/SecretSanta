from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.room import Room

class CRUDRoom:
    def get(self, db: Session, room_id: int) -> Optional[Room]:
        stmt = select(Room).where(Room.id == room_id)
        return db.scalar(stmt)

    def get_multi(self, db: Session) -> List[Room]:
        stmt = select(Room)
        return list(db.scalars(stmt).all())

    def create(self, db: Session, name: str) -> Room:
        room = Room(name=name)
        db.add(room)
        db.commit()
        db.refresh(room)
        return room

crud_room = CRUDRoom()