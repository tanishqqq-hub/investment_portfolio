import logging

import jwt
import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from mysql.connector import MySQLConnection

from portfolio_api.database import get_db
from portfolio_api.schemas import (
    LoginRequest,
    SignupRequest,
    TokenResponse,
    UserResponse,
)
from portfolio_api.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from portfolio_api.settings import get_settings


logger = logging.getLogger(__name__)
router = APIRouter(tags=["authentication"])
bearer_scheme = HTTPBearer(auto_error=False)


@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def signup(
    user: SignupRequest,
    connection: MySQLConnection = Depends(get_db),
) -> UserResponse:
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash, age)
            VALUES (%s, %s, %s, %s)
            """,
            (user.name, user.email, hash_password(user.password), user.age),
        )
        connection.commit()
        return UserResponse(
            id=cursor.lastrowid,
            name=user.name,
            email=user.email,
        )
    except mysql.connector.IntegrityError as error:
        connection.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        ) from error
    except mysql.connector.Error as error:
        connection.rollback()
        logger.error("Account registration failed: %s", error.__class__.__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Account registration is unavailable",
        ) from error
    finally:
        cursor.close()


@router.post("/login", response_model=TokenResponse)
def login(
    user: LoginRequest,
    connection: MySQLConnection = Depends(get_db),
) -> TokenResponse:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, name, email, password_hash, is_active FROM users WHERE email=%s",
            (user.email,),
        )
        account = cursor.fetchone()
        encoded_hash = account["password_hash"] if account else None
        password_valid = verify_password(user.password, encoded_hash)
        if not account or not password_valid or not account["is_active"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        settings = get_settings()
        return TokenResponse(
            accessToken=create_access_token(account["id"]),
            expiresIn=settings.jwt_access_token_minutes * 60,
        )
    except mysql.connector.Error as error:
        logger.error("Login failed: %s", error.__class__.__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login is unavailable",
        ) from error
    finally:
        cursor.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    connection: MySQLConnection = Depends(get_db),
) -> dict[str, object]:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication is required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, name, email FROM users WHERE id=%s AND is_active=TRUE",
            (user_id,),
        )
        account = cursor.fetchone()
        if not account:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return account
    finally:
        cursor.close()
