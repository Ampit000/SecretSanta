from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.gift import Gift

class CRUDGift:
    def get(self, db: Session, gift_id: int) -> Optional[Gift]:
        stmt = select(Gift).where(Gift.id == gift_id)
        return db.scalar(stmt)

    def get_multi_by_user(self, db: Session, user_id: int) -> List[Gift]:
        stmt = select(Gift).where(Gift.user_id == user_id)
        return db.scalars(stmt).all()

    def create(self, db: Session, name: str, user_id: int, url: Optional[str] = None) -> Gift:
        gift = Gift(name=name, url=url, user_id=user_id)
        db.add(gift)
        db.commit()
        db.refresh(gift)
        return gift

crud_gift = CRUDGift()