
from app.database_models import User

from app.exceptions import InvalidCredentialsError, UserExistsError
from app.security import hash_password, verify_password, create_access_token

from app.repositories.user_repository import UserRepository

class AuthService:
    def __init__(self, user_respository: UserRepository):
        self.user_repository = user_respository

    def register_user(
        self,
        user_data,
    ):
        existing_user = self.user_repository.get_user_by_email(user_data.email)

        if existing_user:
            raise UserExistsError("Email already registered")

        # Create new user
        hashed_password = hash_password(user_data.password)
        new_user = User(
            email=user_data.email,
            hashed_password=hashed_password
        )

        created_user = self.user_repository.create_user(new_user)
        return created_user

    def login_user(
        self,
        login_request
    ):
        existing_user = self.user_repository.get_user_by_email(login_request.email)
        

        if not existing_user:
            raise InvalidCredentialsError("Invalid email or password")

        # Verify password
        if not verify_password(login_request.password, existing_user.hashed_password):
            raise InvalidCredentialsError("Invalid email or password")

        return create_access_token(user_id=str(existing_user.id))