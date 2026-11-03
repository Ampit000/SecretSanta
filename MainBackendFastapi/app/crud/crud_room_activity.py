from sqlalchemy.orm import Session

from app.models.room_activity import RoomActivity


class CRUDRoomActivity:
    def create(
        self, db: Session, *, room_id: int, event_type: str, message: str,
        room_status: str, actor_user_id: int | None = None, actor_name: str | None = None,
    ) -> RoomActivity:
        activity = RoomActivity(
            room_id=room_id,
            actor_user_id=actor_user_id,
            actor_name=actor_name,
            event_type=event_type,
            message=message,
            room_status=room_status,
        )
        db.add(activity)
        db.flush()
        return activity

    def get_by_room(self, db: Session, room_id: int) -> list[RoomActivity]:
        return (
            db.query(RoomActivity)
            .filter(RoomActivity.room_id == room_id)
            .order_by(RoomActivity.created_at, RoomActivity.id)
            .all()
        )


crud_room_activity = CRUDRoomActivity()
