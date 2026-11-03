import random

import strawberry
from keycloak.exceptions import KeycloakAuthenticationError, KeycloakError
from sqlalchemy.orm import Session

from app.core.keycloak import keycloak_service
from app.crud.crud_gift import crud_gift
from app.crud.crud_user import crud_user
from app.crud.crud_user_room import crud_user_room
from app.graphql.activity_bus import room_activity_bus
from app.graphql.auth import get_authenticated_user
from app.graphql.types import (
    AddGiftInput, AuthResult, CreateRoomInput, GiftType, JoinRoomInput,
    JoinRoomResult, RefreshResult, RoomType, UserLoginInput, UserRegisterInput,
)
from app.models import Room
from app.models.room_activity import RoomActivity
from app.models.user import User
from app.models.user_room import UserRoom


def _event_payload(event: RoomActivity) -> dict:
    return {
        "id": event.id,
        "room_id": event.room_id,
        "event_type": event.event_type,
        "message": event.message,
        "room_status": event.room_status,
        "actor_name": event.actor_name,
        "created_at": event.created_at.isoformat(),
    }


def _room_creator(db: Session, room_id: int) -> int | None:
    event = db.query(RoomActivity).filter_by(room_id=room_id, event_type="ROOM_CREATED").first()
    return event.actor_user_id if event else None


def _member_or_error(db: Session, room_id: int, user_id: int) -> UserRoom:
    membership = db.query(UserRoom).filter_by(room_id=room_id, user_id=user_id).first()
    if not membership:
        raise Exception("Доступ к комнате есть только у её участников")
    return membership


@strawberry.type
class Mutation:
    @strawberry.mutation
    def add_gift(self, info: strawberry.Info, input: AddGiftInput) -> GiftType:
        db: Session = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user or not current_user.get("username"):
            raise Exception("Требуется авторизация")
        user = db.query(User).filter(User.name == current_user["username"]).first()
        if not user:
            raise Exception("Пользователь не найден в базе данных")
        gift = crud_gift.create(
            db, name=input.name.strip(),
            url=input.url.strip() if input.url and input.url.strip() else None,
            user_id=user.id,
        )
        return GiftType(id=gift.id, name=gift.name, url=gift.url)

    @strawberry.mutation
    def register_user(self, info: strawberry.Info, input: UserRegisterInput) -> AuthResult:
        db: Session = info.context["db"]
        username = input.username.strip()
        if not username:
            return AuthResult(success=False, message="Укажите имя пользователя")
        if db.query(User).filter(User.name == username).first():
            return AuthResult(
                success=False,
                message="Пользователь с таким именем уже существует. Перейдите во вкладку «Вход».",
            )
        try:
            keycloak_service.create_keycloak_user(
                username=username, password=input.password, email=input.email,
            )
        except KeycloakError as error:
            if error.response_code == 409:
                return AuthResult(
                    success=False,
                    message="Пользователь с таким именем уже существует. Перейдите во вкладку «Вход».",
                )
            return AuthResult(success=False, message="Не удалось создать пользователя в Keycloak")
        except Exception as error:
            return AuthResult(success=False, message=f"Ошибка создания пользователя: {error}")
        crud_user.create(db, name=username)
        try:
            tokens = keycloak_service.get_user_tokens(username, input.password)
            return AuthResult(
                success=True, message="Пользователь успешно зарегистрирован",
                access_token=tokens.get("access_token"), refresh_token=tokens.get("refresh_token"),
            )
        except Exception as error:
            return AuthResult(success=True, message=f"Ошибка токена: {error!r}")

    @strawberry.mutation
    def login_user(self, input: UserLoginInput) -> AuthResult:
        try:
            tokens = keycloak_service.get_user_tokens(input.username, input.password)
            return AuthResult(
                success=True, message="Успешный вход",
                access_token=tokens.get("access_token"), refresh_token=tokens.get("refresh_token"),
            )
        except KeycloakAuthenticationError:
            return AuthResult(success=False, message="Неверное имя пользователя или пароль")
        except Exception as error:
            return AuthResult(success=False, message=f"Ошибка авторизации: {error}")

    @strawberry.mutation
    def refresh_token(self, refresh_token: str) -> RefreshResult:
        try:
            new_tokens = keycloak_service.openid_client.refresh_token(refresh_token)
            return RefreshResult(
                success=True, access_token=new_tokens.get("access_token"),
                refresh_token=new_tokens.get("refresh_token"),
            )
        except Exception as error:
            return RefreshResult(success=False, message=str(error))

    @strawberry.mutation
    async def create_room(self, info: strawberry.Info, input: CreateRoomInput) -> RoomType:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        name = input.name.strip()
        if not name:
            raise Exception("Укажите название комнаты")
        try:
            crud_user_room.ensure_single_room(db, user_id=user.id)
            room = Room(name=name, status="Waiting")
            db.add(room)
            db.flush()
            db.add(UserRoom(room_id=room.id, user_id=user.id))
            event = RoomActivity(
                room_id=room.id, actor_user_id=user.id, actor_name=user.name,
                event_type="ROOM_CREATED",
                message="Комната создана и находится в ожидании начала мероприятия.",
                room_status=room.status,
            )
            db.add(event)
            db.commit()
            db.refresh(room)
            payload = _event_payload(event)
            await room_activity_bus.publish(payload)
            return RoomType(id=room.id, name=room.name, status=room.status, is_member=True, is_creator=True)
        except Exception:
            db.rollback()
            raise

    @strawberry.mutation
    async def join_room(self, info: strawberry.Info, input: JoinRoomInput) -> JoinRoomResult:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        room = db.query(Room).filter_by(id=input.room_id).first()
        if not room:
            raise Exception("Комната не найдена")
        existing = db.query(UserRoom).filter_by(room_id=room.id, user_id=user.id).first()
        if existing:
            return JoinRoomResult(success=True, message="Вы уже состоите в этой комнате", room_id=room.id, user_id=user.id)
        try:
            crud_user_room.ensure_single_room(db, user_id=user.id, room_id=room.id)
            existing = db.query(UserRoom).filter_by(room_id=room.id, user_id=user.id).first()
            if existing:
                return JoinRoomResult(success=True, message="Вы уже состоите в этой комнате", room_id=room.id, user_id=user.id)
            room = db.query(Room).filter_by(id=room.id).with_for_update().first()
            if not room:
                raise Exception("Комната не найдена")
            if room.status != "Waiting":
                raise Exception("В комнату можно вступить только до начала мероприятия")
            db.add(UserRoom(room_id=room.id, user_id=user.id))
            event = RoomActivity(
                room_id=room.id, actor_user_id=user.id, actor_name=user.name,
                event_type="USER_JOINED", message=f"{user.name} присоединился к комнате.",
                room_status=room.status,
            )
            db.add(event)
            db.commit()
            payload = _event_payload(event)
            await room_activity_bus.publish(payload)
            return JoinRoomResult(success=True, message="Вы присоединились к комнате", room_id=room.id, user_id=user.id)
        except Exception:
            db.rollback()
            raise

    @strawberry.mutation
    async def start_room(self, info: strawberry.Info, room_id: int) -> RoomType:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        try:
            room = db.query(Room).filter_by(id=room_id).with_for_update().first()
            if not room:
                raise Exception("Комната не найдена")
            if _room_creator(db, room.id) != user.id:
                raise Exception("Начать мероприятие может только создатель комнаты")
            if room.status != "Waiting":
                raise Exception("Начать можно только комнату в ожидании")
            members = db.query(UserRoom).filter_by(room_id=room.id).order_by(UserRoom.id).all()
            if len(members) < 2:
                raise Exception("Для жеребьёвки нужно минимум два участника")
            shuffled = list(members)
            random.SystemRandom().shuffle(shuffled)
            for index, giver in enumerate(shuffled):
                giver.recipient_id = shuffled[(index + 1) % len(shuffled)].user_id
            room.status = "Started"
            event = RoomActivity(
                room_id=room.id, actor_user_id=user.id, actor_name=user.name,
                event_type="ROOM_STARTED", message="Тайный Санта начался! Назначения готовы.",
                room_status=room.status,
            )
            db.add(event)
            db.commit()
            db.refresh(room)
            payload = _event_payload(event)
            await room_activity_bus.publish(payload)
            return RoomType(id=room.id, name=room.name, status=room.status, is_member=True, is_creator=True)
        except Exception:
            db.rollback()
            raise

    @strawberry.mutation
    async def complete_room(self, info: strawberry.Info, room_id: int) -> RoomType:
        db: Session = info.context["db"]
        user = await get_authenticated_user(info, db)
        try:
            room = db.query(Room).filter_by(id=room_id).with_for_update().first()
            if not room:
                raise Exception("Комната не найдена")
            if _room_creator(db, room.id) != user.id:
                raise Exception("Завершить мероприятие может только создатель комнаты")
            if room.status != "Started":
                raise Exception("Завершить можно только начатое мероприятие")
            room.status = "Completed"
            event = RoomActivity(
                room_id=room.id, actor_user_id=user.id, actor_name=user.name,
                event_type="ROOM_COMPLETED", message="Тайный Санта завершён.",
                room_status=room.status,
            )
            db.add(event)
            db.commit()
            db.refresh(room)
            payload = _event_payload(event)
            await room_activity_bus.publish(payload)
            return RoomType(id=room.id, name=room.name, status=room.status, is_member=True, is_creator=True)
        except Exception:
            db.rollback()
            raise
