"""Repository for User persistence and authentication queries."""

from __future__ import annotations

from sqlalchemy.orm import Session

from backend.app.database.models import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> User | None:
        return self.db.query(User).filter(User.email == email.lower().strip()).first()

    def create(self, full_name: str, email: str, hashed_password: str, role: str = "sales_rep") -> User:
        user = User(
            full_name=full_name.strip(),
            email=email.lower().strip(),
            hashed_password=hashed_password,
            role=role,
            is_active=True,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def list_all(self) -> list[User]:
        return self.db.query(User).order_by(User.created_at.desc()).all()
