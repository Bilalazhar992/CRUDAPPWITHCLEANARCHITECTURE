from typing import Dict, Any
from datetime import datetime
from jose import JWTError
from app.queries.user_queries import UserQueries
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES
from app.utils.auth import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import AuthUserSummary, LoginResponse, RefreshResponse, UserResponse
from app.db.database import (
    add_token_to_blocklist,
    is_refresh_token_valid,
    revoke_refresh_token,
    store_refresh_token,
)


class UserImplementation:
    """Business logic implementation for user operations"""
    
    def __init__(self):
        self.user_queries = UserQueries()
    
    async def sign_up(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sign up a new user
        
        Args:
            data: User sign up data (userName, email)
            
        Returns:
            Formatted response with user data
        """
        try:
            user_name = data.get("username", "").strip()
            email = data.get("email", "").strip().lower()
            first_name = data.get("first_name", "").strip()
            last_name = data.get("last_name", "").strip()
            password = data.get("password", "")
            
            # Validation
            if not user_name:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Username is required",
                    MESSAGES.USER_DATA_NOT_VALID
                )
            
            if not email:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Email is required",
                    MESSAGES.USER_DATA_NOT_VALID
                )

            if not first_name or not last_name:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "First name and last name are required",
                    MESSAGES.USER_DATA_NOT_VALID
                )

            if not password:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Password is required",
                    MESSAGES.USER_DATA_NOT_VALID
                )
            
            # Basic email validation
            if "@" not in email or "." not in email.split("@")[1]:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Invalid email format",
                    MESSAGES.USER_DATA_NOT_VALID
                )
            
            # Check if user already exists by email
            existing_user_by_email = await self.user_queries.find_user_by_email(email)
            if existing_user_by_email:
                ResponseService.status = CODE.CONFLICT
                return ResponseService.response_service(
                    STATUS.DUPLICATE,
                    "User with this email already exists",
                    MESSAGES.USER_ALREADY_EXISTS
                )
            
            # Check if username is already taken
            existing_user_by_username = await self.user_queries.find_user_by_username(user_name)
            if existing_user_by_username:
                ResponseService.status = CODE.CONFLICT
                return ResponseService.response_service(
                    STATUS.DUPLICATE,
                    "Username is already taken",
                    MESSAGES.USERNAME_TAKEN
                )
            
            # Create user
            user = await self.user_queries.create_user({
                "username": user_name,
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "role": "user",
                "is_verified": False,
                "password_hash": hash_password(password),
            })

            user_response = UserResponse(
                _id=user.get("_id"),
                username=user.get("username"),
                email=user.get("email"),
                first_name=user.get("first_name"),
                last_name=user.get("last_name"),
                role=user.get("role"),
                is_verified=user.get("is_verified"),
            )
            
            ResponseService.status = CODE.CREATED
            return ResponseService.response_service(
                STATUS.SUCCESS,
                user_response.model_dump(by_alias=False),
                MESSAGES.SUCCESSFULLY_SIGN_UP
            )
            
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def login(self, data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            email = data.get("email", "").strip().lower()
            password = data.get("password", "")

            if not email or not password:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Email and password are required",
                    MESSAGES.USER_DATA_NOT_VALID
                )

            user = await self.user_queries.find_user_by_email(email)
            if not user:
                ResponseService.status = CODE.UNAUTHORIZED
                return ResponseService.response_service(
                    STATUS.UNAUTHORIZED,
                    "Invalid credentials",
                    MESSAGES.INVALID_CREDENTIALS
                )

            if not verify_password(password, user.get("password_hash", "")):
                ResponseService.status = CODE.UNAUTHORIZED
                return ResponseService.response_service(
                    STATUS.UNAUTHORIZED,
                    "Invalid credentials",
                    MESSAGES.INVALID_CREDENTIALS
                )

            role = user.get("role", "user")
            access_token, _, access_exp = create_access_token(email, role)
            refresh_token, refresh_jti, refresh_exp = create_refresh_token(email, role)

            await store_refresh_token(email, refresh_jti, refresh_exp)

            user_summary = AuthUserSummary(
                _id=user.get("_id"),
                username=user.get("username"),
                email=user.get("email"),
                role=role,
            )

            login_response = LoginResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="bearer",
                expires_at=access_exp.isoformat(),
                user=user_summary,
            )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                login_response.model_dump(by_alias=False),
                MESSAGES.SIGN_IN_SUCCESSFULLY
            )

        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def refresh_token(self, data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            refresh_token = data.get("refresh_token", "")
            if not refresh_token:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Refresh token is required",
                    MESSAGES.USER_DATA_NOT_VALID
                )

            try:
                payload = decode_token(refresh_token)
            except JWTError:
                ResponseService.status = CODE.UNAUTHORIZED
                return ResponseService.response_service(
                    STATUS.UNAUTHORIZED,
                    "Invalid refresh token",
                    MESSAGES.INVALID_CREDENTIALS
                )

            if payload.get("type") != "refresh":
                ResponseService.status = CODE.UNAUTHORIZED
                return ResponseService.response_service(
                    STATUS.UNAUTHORIZED,
                    "Invalid token type",
                    MESSAGES.INVALID_CREDENTIALS
                )

            jti = payload.get("jti")
            if not jti or not await is_refresh_token_valid(jti):
                ResponseService.status = CODE.UNAUTHORIZED
                return ResponseService.response_service(
                    STATUS.UNAUTHORIZED,
                    "Refresh token is invalid or revoked",
                    MESSAGES.INVALID_CREDENTIALS
                )

            email = payload.get("sub")
            role = payload.get("role", "user")

            await revoke_refresh_token(jti)

            access_token, _, access_exp = create_access_token(email, role)
            new_refresh_token, refresh_jti, refresh_exp = create_refresh_token(email, role)
            await store_refresh_token(email, refresh_jti, refresh_exp)

            refresh_response = RefreshResponse(
                access_token=access_token,
                refresh_token=new_refresh_token,
                token_type="bearer",
                expires_at=access_exp.isoformat(),
            )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                refresh_response.model_dump(by_alias=False),
                "Token refreshed successfully"
            )

        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def logout(self, access_token: str, data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            try:
                access_payload = decode_token(access_token)
            except JWTError:
                ResponseService.status = CODE.UNAUTHORIZED
                return ResponseService.response_service(
                    STATUS.UNAUTHORIZED,
                    "Invalid access token",
                    MESSAGES.INVALID_CREDENTIALS
                )

            access_jti = access_payload.get("jti")
            access_exp = access_payload.get("exp")
            if access_jti and access_exp:
                await add_token_to_blocklist(
                    access_jti,
                    datetime.fromtimestamp(access_exp)
                )

            refresh_token = data.get("refresh_token")
            if refresh_token:
                try:
                    refresh_payload = decode_token(refresh_token)
                    refresh_jti = refresh_payload.get("jti")
                    if refresh_jti:
                        await revoke_refresh_token(refresh_jti)
                except JWTError:
                    pass

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                "Logged out",
                MESSAGES.SIGN_OUT_SUCCESSFULLY
            )

        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

    async def get_me(self, user: Dict[str, Any]) -> Dict[str, Any]:
        try:
            user_response = UserResponse(
                _id=user.get("_id"),
                username=user.get("username"),
                email=user.get("email"),
                first_name=user.get("first_name"),
                last_name=user.get("last_name"),
                role=user.get("role"),
                is_verified=user.get("is_verified"),
            )
            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                user_response.model_dump(by_alias=False),
                MESSAGES.PROFILE_FETCHED
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION
            )

