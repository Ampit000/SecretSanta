# Secret Santa

Веб-приложение для организации обмена подарками: комнаты, списки желаний и назначение получателей. Backend предоставляет GraphQL API на FastAPI, frontend сделан на Vue 3; для пользователей и входа используется Keycloak.

## Запуск backend

Нужны Docker и Docker Compose. Создайте `MainBackendFastapi/.env`:

```env
POSTGRES_USER=secretsanta
POSTGRES_PASSWORD=change-me
POSTGRES_DB=secretsanta
KC_ADMIN_USERNAME=admin
KC_ADMIN_PASSWORD=change-me
KC_URL=http://keycloak:8080
KC_REALM=secretsanta
KC_REALM_NAME=master
KC_CLIENT_ID=secretsanta
```

Затем запустите сервисы:

```bash
cd MainBackendFastapi
docker compose up --build
```

GraphQL API будет доступен по адресу <http://localhost:8000/graphql>, Keycloak — <http://localhost:8080>.

## Запуск frontend

Нужен Node.js 22.18+.

```bash
cd frontend
npm install
npm run dev
```

По умолчанию frontend обращается к `http://localhost:8000/graphql`. При необходимости задайте `VITE_GRAPHQL_URL` и `VITE_GRAPHQL_WS_URL` в `frontend/.env`.
