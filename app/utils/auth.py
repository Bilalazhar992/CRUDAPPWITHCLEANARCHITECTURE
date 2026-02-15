from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple
from uuid import uuid4

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings
from app.db.database import is_token_blocked
from app.queries.user_queries import UserQueries

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/user/login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def _create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> Tuple[str, str, datetime]:
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode: Dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "jti": str(uuid4()),
        "exp": expire,
    }
    if extra_claims:
        to_encode.update(extra_claims)

    encoded = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded, to_encode["jti"], expire


def create_access_token(subject: str, role: str) -> Tuple[str, str, datetime]:
    expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return _create_token(subject, "access", expires, {"role": role})


def create_refresh_token(subject: str, role: str) -> Tuple[str, str, datetime]:
    expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    return _create_token(subject, "refresh", expires, {"role": role})


def decode_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])


def _auth_error(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, Any]:
    try:
        payload = decode_token(token)
    except JWTError:
        raise _auth_error("Invalid token")

    if payload.get("type") != "access":
        raise _auth_error("Invalid token type")

    jti = payload.get("jti")
    if not jti:
        raise _auth_error("Invalid token")

    if await is_token_blocked(jti):
        raise _auth_error("Token revoked")

    email = payload.get("sub")
    if not email:
        raise _auth_error("Invalid token")

    user = await UserQueries().find_user_by_email(email)
    if not user:
        raise _auth_error("User not found")

    return user


def require_roles(*allowed_roles: str):
    async def _role_checker(current_user: Dict[str, Any] = Depends(get_current_user)) -> bool:
        role = current_user.get("role", "user")
        if role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )
        return True

    return _role_checker
    