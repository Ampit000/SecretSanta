from datetime import timezone
from typing import AsyncGenerator, List, Optional

import strawberry
from sqlalchemy.orm import Session

from app.crud.crud_user import crud_user
from app.graphql.activity_bus import room_activity_bus
from app.graphql.auth import get_authenticated_user
from app.graphql.types import (
    GiftType, RecipientType, RoomActivityType, RoomAssignmentType,
    RoomParticipantType, RoomType, UserType,
)
from app.models import Room
from app.models.room_activity import RoomActivity
from app.models.user import User
from app.models.user_room import UserRoom


def _activity_type(event: RoomActivity) -> RoomActivityType:
    created_at = event.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    return RoomActivityType(
        id=event.id,
        event_type=event.event_type,
        message=event.message,
        room_status=event.room_status,
        actor_name=event.actor_name,
        created_at=created_at.isoformat(),
    )


def _dict_activity(event: dict) -> RoomActivityType:
    return RoomActivityType(
        id=event["id"], event_type=event["event_type"], message=event["message"],
        room_status=event["room_status"], actor_name=event.get("actor_name"),
        created_at=event["created_at"],
    )


@strawberry.type
class Query:
    @strawberry.field
    def get_rooms(self, info: strawberry.Info) -> List[RoomType]:
        db: Session = info.context["db"]
        current_user = info.context.get("current_user")
        username = current_user.get("username") if current_user else None
        user = db.query(User).filter(User.name == username).first() if username else None
        rooms = db.query(Room).order_by(Room.id.desc()).all()
        result = []
        for room in rooms:
            membership = None
            creator_id = None
            if user:
                membership = db.query(UserRoom).filter_by(room_id=room.id, user_id=user.id).first()
            created = db.query(RoomActivity).filter_by(room_id=room.id, event_type="ROOM_CREATED").first()
            if created:
                creator_id = created.actor_user_id
            result.append(RoomType(
                id=room.id, name=room.name, status=room.status,
                is_member=membership is not None,
                is_creator=bool(user and creator_id == user.id),
            ))
        return result

    @strawberry.field
    def get_users(self, info: strawberry.Info) -> List[UserType]:
        db: Session = info.context["db"]
        return [UserType(id=user.id, name=user.name) for user in crud_user.get_multi(db)]

    @strawberry.field
    def get_user(self, info: strawberry.Info, user_id: int) -> Optional[UserType]:
        db: Session = info.context["db"]
        user = crud_user.get(db, user_id)
        return UserType(id=user.id, name=user.name) if user else None

    @strawberry.field
    async def me(self, info: strawberry.Info) -> str:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        return f"Вы вошли как {user.name} (ID: {user.id})"

    @strawberry.field
    async def get_my_wishlist(self, info: strawberry.Info) -> List[GiftType]:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        return [GiftType(id=g.id, name=g.name, url=g.url) for g in user.gifts]

    @strawberry.field
    async def get_room_users(self, info: strawberry.Info, room_id: int) -> List[RoomParticipantType]:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        _require_member(db, user, room_id)
        associations = (
            db.query(UserRoom).filter(UserRoom.room_id == room_id)
            .order_by(UserRoom.id).all()
        )
        return [
            RoomParticipantType(
                id=association.user.id,
                name=association.user.name,
                wishlist=[GiftType(id=g.id, name=g.name, url=g.url) for g in association.user.gifts],
            )
            for association in associations
        ]

    @strawberry.field
    async def my_recipient(self, info: strawberry.Info, room_id: int) -> Optional[RecipientType]:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        _require_member(db, user, room_id)
        room = db.query(Room).filter(Room.id == room_id).first()
        if not room or room.status not in ("Started", "Completed"):
            return None
        association = db.query(UserRoom).filter_by(room_id=room_id, user_id=user.id).first()
        recipient = db.query(User).filter(User.id == association.recipient_id).first() if association and association.recipient_id else None
        if not recipient:
            return None
        return RecipientType(
            id=recipient.id, name=recipient.name,
            wishlist=[GiftType(id=g.id, name=g.name, url=g.url) for g in recipient.gifts],
        )

    @strawberry.field
    async def get_room_assignments(self, info: strawberry.Info, room_id: int) -> List[RoomAssignmentType]:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        _require_member(db, user, room_id)
        room = db.query(Room).filter(Room.id == room_id).first()
        if not room or room.status not in ("Started", "Completed"):
            return []
        associations = db.query(UserRoom).filter(UserRoom.room_id == room_id).order_by(UserRoom.id).all()
        return [
            RoomAssignmentType(
                giver=UserType(id=row.user.id, name=row.user.name),
                recipient=UserType(id=row.recipient.id, name=row.recipient.name),
            )
            for row in associations if row.recipient is not None
        ]

    @strawberry.field
    async def get_room_activity(self, info: strawberry.Info, room_id: int) -> List[RoomActivityType]:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        _require_member(db, user, room_id)
        events = db.query(RoomActivity).filter_by(room_id=room_id).order_by(RoomActivity.created_at, RoomActivity.id).all()
        return [_activity_type(event) for event in events]

def _require_member(db: Session, user: User, room_id: int) -> None:
    if not db.query(UserRoom).filter_by(room_id=room_id, user_id=user.id).first():
        raise Exception("Доступ к комнате есть только у её участников")


@strawberry.type
class Subscription:
    @strawberry.subscription
    async def room_activity(self, info: strawberry.Info, room_id: int) -> AsyncGenerator[RoomActivityType, None]:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        _require_member(db, user, room_id)
        async for event in room_activity_bus.subscribe(room_id):
            yield _dict_activity(event)
