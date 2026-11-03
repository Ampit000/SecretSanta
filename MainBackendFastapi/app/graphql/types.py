from typing import Optional

import strawberry


@strawberry.type
class UserType:
    id: int
    name: str


@strawberry.type
class GiftType:
    id: int
    name: str
    url: Optional[str] = None


@strawberry.type
class RecipientType:
    id: int
    name: str
    wishlist: list[GiftType]


@strawberry.type
class AuthResult:
    success: bool
    message: str
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None


@strawberry.type
class RefreshResult:
    success: bool
    access_token: str | None = None
    refresh_token: str | None = None
    message: str | None = None

@strawberry.type
class JoinRoomResult:
    success: bool
    message: str
    room_id: Optional[int] = None
    user_id: Optional[int] = None

@strawberry.input
class UserRegisterInput:
    username: str
    password: str
    email: Optional[str] = None

@strawberry.input
class UserLoginInput:
    username: str
    password: str

@strawberry.input
class CreateRoomInput:
    name: str


@strawberry.input
class AddGiftInput:
    name: str
    url: Optional[str] = None

@strawberry.type
class RoomType:
    id: int
    name: str
    status: str
    is_member: bool = False
    is_creator: bool = False


@strawberry.type
class RoomParticipantType:
    id: int
    name: str
    wishlist: list[GiftType]


@strawberry.type
class RoomAssignmentType:
    giver: UserType
    recipient: UserType


@strawberry.type
class RoomActivityType:
    id: int
    event_type: str
    message: str
    room_status: str
    actor_name: Optional[str]
    created_at: str


@strawberry.input
class JoinRoomInput:
    room_id: int
