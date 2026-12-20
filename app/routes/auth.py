from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_auth_service
from app.exceptions import InvalidCredentialsError, UserExistsError
from app.schemas import UserCreate, UserResponse, TokenResponse, LoginRequest
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201, response_model=UserResponse)
def register_user(
    user_data: UserCreate,
    service: AuthService = Depends(get_auth_service)
):
    try:
        return service.register_user(user_data)
    except UserExistsError:
        raise HTTPException(status_code=400, detail="Email already registered")




@router.post("/login", status_code=200, response_model=TokenResponse)
def login_user(
    login_request: LoginRequest,
    repository: AuthService = Depends(get_auth_service)
):
    try:
        access_token = repository.login_user(login_request)
        return TokenResponse(access_token=access_token)
    except InvalidCredentialsError:
        raise HTTPException(status_code=400, detail="Invalid email or password")