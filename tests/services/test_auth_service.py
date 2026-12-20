from app.services import auth_service
from app.schemas import UserCreate, LoginRequest
from app.database_models import User
from app.exceptions import UserExistsError, InvalidCredentialsError
from app.security import verify_password, verify_token, hash_password

import pytest
from uuid import uuid4


def test_register_user_success(mock_user_repository, auth_service_with_mock_repo):
    user_data = UserCreate(
        email="newuser@example.com",
        password="SecurePassword123!"
    )
    mock_user_repository.get_user_by_email.return_value = None
    auth_service_with_mock_repo.register_user(user_data)
    created_user = mock_user_repository.create_user.call_args.args[0]
    # Check returned user
    mock_user_repository.create_user.assert_called_once()
    mock_user_repository.get_user_by_email.assert_called_once_with(user_data.email)
    assert created_user.email == user_data.email
    assert created_user.hashed_password != user_data.password
    assert verify_password(
        user_data.password,
        created_user.hashed_password
    )


def test_register_user_duplicate_email(mock_user_repository, auth_service_with_mock_repo):
    user_data = UserCreate(
        email="duplicate@example.com",
        password="SecurePassword123!"
    )
    mock_user_repository.get_user_by_email.return_value = User(
                                                                email=user_data.email
                                                            )

    with pytest.raises(UserExistsError):
        auth_service_with_mock_repo.register_user(user_data)

    mock_user_repository.get_user_by_email.assert_called_once_with(
    user_data.email
    )
    mock_user_repository.create_user.assert_not_called()



def test_login_user_success(mock_user_repository, auth_service_with_mock_repo):
    user_data = UserCreate(
        email="login@example.com",
        password="SecurePassword123!"
    )


    login_request = LoginRequest(
        email=user_data.email,
        password=user_data.password
    )

    user = User(
    id=uuid4(),
    email=user_data.email,
    hashed_password=hash_password(user_data.password)
)

    mock_user_repository.get_user_by_email.return_value = user
    
    access_token = auth_service_with_mock_repo.login_user(
        login_request
    )

    assert isinstance(access_token, str)
    assert access_token

    # Decode and validate the JWT
    token_user_id = verify_token(access_token)

    assert token_user_id == user.id


def test_login_user_email_not_found(mock_user_repository, auth_service_with_mock_repo):
    login_request = LoginRequest(
        email="nonexistent@example.com",
        password="SecurePassword123!"
    )

    mock_user_repository.get_user_by_email.return_value = None

    with pytest.raises(
        InvalidCredentialsError,
        match="Invalid email or password"
    ):
        auth_service_with_mock_repo.login_user(login_request)

    mock_user_repository.get_user_by_email.assert_called_once_with(
    login_request.email
    )


def test_login_user_incorrect_password(mock_user_repository, auth_service_with_mock_repo):
    user_data = UserCreate(
        email="login@example.com",
        password="SecurePassword123!"
    )

    login_request = LoginRequest(
        email=user_data.email,
        password="WrongPassword123!"
    )

    user = User(
        id=uuid4(),
        email=user_data.email,
        hashed_password=hash_password(user_data.password)
    )

    mock_user_repository.get_user_by_email.return_value = user    

    with pytest.raises(
        InvalidCredentialsError,
        match="Invalid email or password"
    ):
        auth_service_with_mock_repo.login_user(login_request)

    mock_user_repository.get_user_by_email.assert_called_once_with(
    login_request.email
    )
