from sqlalchemy import text

from app.core.database import engine


def upgrade_schema() -> None:
    """Применяет небольшие совместимые миграции для существующей базы."""
    with engine.begin() as connection:
        connection.execute(text(
            "ALTER TABLE user_rooms "
            "ADD COLUMN IF NOT EXISTS recipient_id INTEGER "
            "REFERENCES users(id) ON DELETE SET NULL"
        ))
