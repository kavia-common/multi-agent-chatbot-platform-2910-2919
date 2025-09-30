from datetime import timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import os

from ..schemas.auth import RegisterRequest, RegisterResponse, LoginResponse
from ..utils.deps import get_db_dep
from ..utils.security import create_access_token, get_password_context

router = APIRouter()

pwd_context: CryptContext = get_password_context()

JWT_SECRET = os.getenv("JWT_SECRET", "change-this-secret-in-env")
JWT_ALG = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))


def _get_user_by_email(db: Session, email: str):
    stmt = text("SELECT id, email, display_name, password_hash, is_active, is_admin FROM users WHERE email = :email")
    return db.execute(stmt, {"email": email}).mappings().first()


def _create_user(db: Session, email: str, display_name: Optional[str], password_hash: str):
    stmt = text("""
        INSERT INTO users (email, display_name, password_hash)
        VALUES (:email, :display_name, :password_hash)
        RETURNING id, email, display_name, is_active, is_admin, created_at, updated_at
    """)
    return db.execute(stmt, {"email": email, "display_name": display_name, "password_hash": password_hash}).mappings().first()


# PUBLIC_INTERFACE
@router.post("/register", summary="Register a new user", response_model=RegisterResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db_dep)) -> RegisterResponse:
    """
    Register a new user with email and password.

    Parameters:
        payload: RegisterRequest with email, password, and optional display_name.
        db: SQLAlchemy session.

    Returns:
        RegisterResponse containing user info and JWT token.
    """
    existing = _get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    password_hash = pwd_context.hash(payload.password)
    user = _create_user(db, payload.email, payload.display_name, password_hash)
    db.commit()

    token = create_access_token({"sub": str(user["id"]), "email": user["email"]}, expires_delta=timedelta(minutes=JWT_EXPIRE_MINUTES))
    return RegisterResponse(
        id=str(user["id"]),
        email=user["email"],
        display_name=user["display_name"],
        is_active=user["is_active"],
        is_admin=user["is_admin"],
        access_token=token,
        token_type="bearer",
    )


# PUBLIC_INTERFACE
@router.post("/login", summary="Login with email and password", response_model=LoginResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db_dep)) -> LoginResponse:
    """
    Login endpoint compatible with OAuth2PasswordRequestForm.

    Parameters:
        form_data: Contains username (email) and password.
        db: SQLAlchemy session.

    Returns:
        LoginResponse with JWT access token.
    """
    user = _get_user_by_email(db, form_data.username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not pwd_context.verify(form_data.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token({"sub": str(user["id"]), "email": user["email"]}, expires_delta=timedelta(minutes=JWT_EXPIRE_MINUTES))
    return LoginResponse(access_token=token, token_type="bearer")
