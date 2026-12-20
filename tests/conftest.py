import os
from unittest.mock import Mock

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

from app.database_models import Task, User
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService

from app.repositories.user_repository import UserRepository
load_dotenv()
from app.services.auth_service import AuthService


@pytest.fixture(scope="session")
def test_session_factory():
    engine = create_engine(os.environ["TEST_DATABASE_URL"])
    try:
        yield sessionmaker(autocommit=False, autoflush=False, bind=engine)
    finally:
        engine.dispose()

@pytest.fixture
def db_session(test_session_factory, reset_database):
    with test_session_factory() as db:
        yield db

@pytest.fixture
def task_repository(db_session):
    return TaskRepository(db_session)

@pytest.fixture
def mock_task_repository():
    return Mock(spec=TaskRepository)

@pytest.fixture
def task_service(task_repository):
    return TaskService(task_repository)

@pytest.fixture
def task_service_with_mock_repo(mock_task_repository):
    return TaskService(mock_task_repository)


@pytest.fixture
def user_repository(db_session):
    return UserRepository(db_session)

@pytest.fixture
def mock_user_repository():
    return Mock(spec=UserRepository)

@pytest.fixture
def auth_service(user_repository):
    return AuthService(user_repository)

@pytest.fixture
def auth_service_with_mock_repo(mock_user_repository):
    return AuthService(mock_user_repository)

@pytest.fixture
def sample_task():
    return {
        "title": "Test Title",
        "description": "Test Description",
        "due_date": "2026-09-30",
    }

@pytest.fixture
def client(test_session_factory, reset_database, monkeypatch):
    from app.database import get_db
    from app.main import app

    def get_test_db():
        with test_session_factory() as test_db:
            yield test_db

    monkeypatch.setitem(app.dependency_overrides, get_db, get_test_db)
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def reset_database(test_session_factory):
    with test_session_factory() as db:
        db.execute(delete(Task))
        db.execute(delete(User))
        db.commit()

        yield

        db.execute(delete(Task))
        db.execute(delete(User))
        db.commit()


@pytest.fixture
def test_user(test_session_factory, reset_database):
    from app.security import hash_password

    with test_session_factory() as db:
        user = User(
            email="testuser@gmail.com",
            hashed_password=hash_password("testpassword"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


@pytest.fixture
def auth_headers(test_user):
    from app.security import create_access_token

    user_id = str(test_user.id)
    token = create_access_token(
        user_id=user_id
    )

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def second_user(test_session_factory, reset_database):
    from app.security import hash_password

    with test_session_factory() as db:
        user = User(
            email="seconduser@example.com",
            hashed_password=hash_password("testpassword"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user



