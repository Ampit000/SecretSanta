# Secret Santa Backend

Backend приложения для обмена подарками: FastAPI, GraphQL API, PostgreSQL и Keycloak.

## Настройки окружения

Создайте файл `.env` в этой папке. Он должен содержать:

```env
POSTGRES_USER=...
POSTGRES_PASSWORD=...
POSTGRES_DB=...
POSTGRES_HOST=...
POSTGRES_PORT=5432

KC_ADMIN_USERNAME=...
KC_ADMIN_PASSWORD=...
KC_URL=...
KC_REALM=...
KC_REALM_NAME=...
KC_CLIENT_ID=...
```

Для запуска через Docker Compose укажите `KC_URL=http://keycloak:8080`, чтобы backend мог обратиться к Keycloak внутри Docker-сети. При запуске backend напрямую с компьютера обычно используется адрес `http://localhost:8080`.

## Запуск через Docker Compose

Нужны Docker и Docker Compose. Из этой папки выполните:

```bash
docker compose up --build
```

GraphQL API: <http://localhost:8000/graphql>. Keycloak: <http://localhost:8080>.

## Локальный запуск backend

Нужен Python 3.12 и доступные PostgreSQL и Keycloak, настроенные в `.env`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

GraphQL API по умолчанию доступен на <http://localhost:8000/graphql>.
