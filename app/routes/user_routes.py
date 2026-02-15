from fastapi import APIRouter, Request, Depends
from app.controllers.user_controller import UserController
from app.models.user import (
    LoginRequest,
    RefreshTokenRequest,
    LogoutRequest,
    UserSignupRequest,
    UserResponse,
    LoginResponse,
    RefreshResponse,
)
from app.models.base_schema import ResponseEnvelope
from app.utils.auth import get_current_user, oauth2_scheme


router = APIRouter(prefix="/api/user", tags=["User"])
user_controller = UserController()


@router.post("/sign-up", response_model=ResponseEnvelope[UserResponse])
async def sign_up(request: Request, sign_up_data: UserSignupRequest):
    """
    Sign up a new user
    
    - **userName**: Username for the new user
    - **email**: Email address for the new user
    """
    return await user_controller.sign_up(request, sign_up_data)


@router.post("/login", response_model=ResponseEnvelope[LoginResponse])
async def login(request: Request, login_data: LoginRequest):
    return await user_controller.login(request, login_data)


@router.post("/refresh", response_model=ResponseEnvelope[RefreshResponse])
async def refresh_token(request: Request, refresh_data: RefreshTokenRequest):
    return await user_controller.refresh_token(request, refresh_data)


@router.post("/logout", response_model=ResponseEnvelope[str])
async def logout(
    request: Request,
    logout_data: LogoutRequest,
    access_token: str = Depends(oauth2_scheme),
):
    return await user_controller.logout(request, access_token, logout_data)


@router.get("/me", response_model=ResponseEnvelope[UserResponse])
async def me(current_user: dict = Depends(get_current_user)):
    return await user_controller.get_me(current_user)

