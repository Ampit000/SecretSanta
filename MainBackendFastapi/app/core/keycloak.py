import os
import httpx
from jose import jwt, JWTError
from fastapi import HTTPException, status
from keycloak import KeycloakAdmin, KeycloakOpenID
from dotenv import load_dotenv

load_dotenv()

KC_ADMIN_USERNAME = os.getenv("KC_ADMIN_USERNAME")
KC_ADMIN_PASSWORD = os.getenv("KC_ADMIN_PASSWORD")
KC_URL = os.getenv("KC_URL")
KC_REALM = os.getenv("KC_REALM")
KC_REALM_NAME = os.getenv("KC_REALM_NAME")
KC_CLIENT_ID = os.getenv("KC_CLIENT_ID")

JWKS_URL = f"{KC_URL}/realms/{KC_REALM}/protocol/openid-connect/certs"

jwks_cache = None


class KeycloakService:
    def __init__(self):
        self.server_url = KC_URL
        self.realm_name = KC_REALM
        self.client_id = KC_CLIENT_ID

        self.openid_client = KeycloakOpenID(
            server_url=f"{self.server_url}/",
            realm_name=self.realm_name,
            client_id=self.client_id
        )

    def get_admin_client(self) -> KeycloakAdmin:
        return KeycloakAdmin(
            server_url=f"{self.server_url}/",
            username=KC_ADMIN_USERNAME,
            password=KC_ADMIN_PASSWORD,
            realm_name=self.realm_name,
            user_realm_name=KC_REALM_NAME,
            verify=True
        )

    def create_keycloak_user(self, username: str, password: str, email: str | None = None):
        admin = self.get_admin_client()
        return admin.create_user({
            "username": username,
            "email": email or f"{username}@example.com",
            "firstName": username,
            "lastName": "User",
            "enabled": True,
            "emailVerified": True,
            "requiredActions": [],
            "credentials": [{
                "value": password,
                "type": "password",
                "temporary": False
            }]
        })

    def get_user_tokens(self, username: str, password: str) -> dict:
        return self.openid_client.token(
            username=username,
            password=password,
            grant_type="password"
        )

    async def get_jwks(self):
        global jwks_cache
        if not jwks_cache:
            async with httpx.AsyncClient() as client:
                response = await client.get(JWKS_URL)
                jwks_cache = response.json()
        return jwks_cache

    async def verify_keycloak_token(self, token: str) -> dict:
        jwks = await self.get_jwks()
        payload = jwt.decode(
            token,
            key=jwks,
            algorithms=["RS256"],
            options={"verify_aud": False}
        )
        return payload



keycloak_service = KeycloakService()