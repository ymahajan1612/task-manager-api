from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.database_models import User

from app.services.task_service import TaskService
from app.services.auth_service import AuthService

from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository

bearer = HTTPBearer()


def get_task_repository(
    db: Session = Depends(get_db),
) -> TaskRepository:
    return TaskRepository(db)


def get_task_service(
    repository: TaskRepository = Depends(get_task_repository),
) -> TaskService:
    return TaskService(repository)


def get_user_repository(
        db: Session = Depends(get_db)
) -> UserRepository:
    return UserRepository(db)


def get_auth_service(
    repository: UserRepository = Depends(get_user_repository),
) -> AuthService:
    return AuthService(repository)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    repository: UserRepository = Depends(get_user_repository)
) -> User:
    from app.security import verify_token  # Import here to avoid circular import

    token = credentials.credentials
    user_id = verify_token(token)
    user = repository.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )

    return user