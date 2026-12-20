from sqlalchemy import select
from app.database_models import User
from sqlalchemy.orm import Session
from uuid import UUID


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id: UUID) -> User | None:
        return self.db.get(User, user_id)

    def get_user_by_email(self, user_email: str) -> User | None:
        stmt = select(User).where(User.email == user_email)
        existing_user = self.db.execute(stmt).scalar_one_or_none()

        return existing_user

    def create_user(self, new_user: User) -> User:
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)

        return new_user