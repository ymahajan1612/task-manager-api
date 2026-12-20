from uuid import uuid4

from app.database_models import User
from app.security import hash_password


def test_create_user_success(user_repository, db_session):
    user = User(
        email="newuser@example.com",
        hashed_password=hash_password("SecurePassword123!")
    )

    created_user = user_repository.create_user(user)

    assert created_user.id is not None

    db_session.expunge_all()

    persisted_user = db_session.get(User, created_user.id)

    assert persisted_user is not None
    assert persisted_user.id == created_user.id
    assert persisted_user.email == user.email
    assert persisted_user.hashed_password == user.hashed_password


def test_get_user_by_email_success(user_repository, test_user):
    result = user_repository.get_user_by_email(test_user.email)

    assert result is not None
    assert result.id == test_user.id
    assert result.email == test_user.email
    assert result.hashed_password == test_user.hashed_password


def test_get_user_by_email_not_found(user_repository):
    result = user_repository.get_user_by_email(
        "nonexistent@example.com"
    )

    assert result is None


def test_get_user_by_id_success(user_repository, test_user):
    result = user_repository.get_user_by_id(test_user.id)

    assert result is not None
    assert result.id == test_user.id
    assert result.email == test_user.email
    assert result.hashed_password == test_user.hashed_password


def test_get_user_by_id_not_found(user_repository):
    result = user_repository.get_user_by_id(uuid4())

    assert result is None