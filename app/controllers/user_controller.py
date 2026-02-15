from fastapi import Request
from app.services.user_implementation import UserImplementation
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES
from app.models.user import (
    LoginRequest,
    RefreshTokenRequest,
    LogoutRequest,
    UserSignupRequest,
)


class UserController:
    """Controller for handling user-related HTTP requests"""
    
    def __init__(self):
        self.user_implementation = UserImplementation()
    
    async def sign_up(self, request: Request, sign_up_data: UserSignupRequest):
        """
        Sign up endpoint
        
        Args:
            request: FastAPI request object
            sign_up_data: Sign up request data
            
        Returns:
            Formatted response
        """
        try:
            response = await self.user_implementation.sign_up(sign_up_data.model_dump())
            
            return response
            
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def login(self, request: Request, login_data: LoginRequest):
        try:
            response = await self.user_implementation.login(login_data.model_dump())
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def refresh_token(self, request: Request, refresh_data: RefreshTokenRequest):
        try:
            response = await self.user_implementation.refresh_token(refresh_data.model_dump())
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def logout(self, request: Request, access_token: str, logout_data: LogoutRequest):
        try:
            response = await self.user_implementation.logout(
                access_token,
                logout_data.model_dump()
            )
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def get_me(self, user: dict):
        try:
            response = await self.user_implementation.get_me(user)
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

