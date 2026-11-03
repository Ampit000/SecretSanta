from starlette.requests import HTTPConnection

from app.core.database import get_db


async def get_context(request: HTTPConnection):
    db_gen = get_db()
    db = next(db_gen)
    try:
        yield {
            "db": db,
            "current_user": getattr(request.state, "current_user", None) if request else None,
            "request": request,
        }
    finally:
        db_gen.close()
