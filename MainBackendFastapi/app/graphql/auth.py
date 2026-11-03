from fastapi import WebSocket
from sqlalchemy.orm import Session

from app.core.keycloak import keycloak_service
from app.models.user import User


async def get_authenticated_user(info, db: Session) -> User:
    current_user = info.context.get("current_user")
    username = current_user.get("username") if current_user else None

    if not username:
        request = info.context.get("request")
        connection_params = info.context.get("connection_params") or {}
        auth_header = connection_params.get("Authorization") or connection_params.get("authorization")
        if not auth_header and request is not None:
            auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            payload = await keycloak_service.verify_keycloak_token(auth_header[7:].strip())
            username = payload.get("preferred_username")

    if not username:
        raise Exception("Требуется авторизация")

    user = db.query(User).filter(User.name == username).first()
    if not user:
        raise Exception("Пользователь не найден в базе данных")
    return user
