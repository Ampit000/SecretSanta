from fastapi import HTTPException, status
from jose import ExpiredSignatureError, JWTError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.keycloak import keycloak_service


class KeycloakAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request.state.current_user = None
        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return await call_next(request)

        token = auth_header.split(" ")[1]
        if not token or token in ("null", "undefined"):
            return await call_next(request)

        try:
            payload = await keycloak_service.verify_keycloak_token(token)
            request.state.current_user = {
                "id": payload.get("sub"),
                "username": payload.get("preferred_username"),
                "email": payload.get("email"),
                "roles": payload.get("realm_access", {}).get("roles", []),
            }
        except ExpiredSignatureError:
            body = await request.body()
            if b"refreshToken" in body or b"refresh_token" in body:
                return await call_next(request)

            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "code": "TOKEN_EXPIRED",
                    "detail": "Срок действия access токена истек",
                },
            )
        except (JWTError, HTTPException) as error:
            error_msg = error.detail if isinstance(error, HTTPException) else str(error)
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "code": "INVALID_TOKEN",
                    "detail": f"Недействительный токен: {error_msg}",
                },
            )
        except Exception as error:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "code": "AUTH_ERROR",
                    "detail": f"Ошибка авторизации: {str(error)}",
                },
            )

        return await call_next(request)
