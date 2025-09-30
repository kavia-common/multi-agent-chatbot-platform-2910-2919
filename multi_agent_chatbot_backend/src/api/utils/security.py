import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt
from passlib.context import CryptContext


# PUBLIC_INTERFACE
def get_password_context() -> CryptContext:
    """Returns a password hashing context using bcrypt."""
    return CryptContext(schemes=["bcrypt"], deprecated="auto")


# PUBLIC_INTERFACE
def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=60))
    to_encode.update({"exp": expire})
    secret = os.getenv("JWT_SECRET", "change-this-secret-in-env")
    algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    return jwt.encode(to_encode, secret, algorithm=algorithm)


# PUBLIC_INTERFACE
def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode a JWT token and return payload."""
    secret = os.getenv("JWT_SECRET", "change-this-secret-in-env")
    algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    return jwt.decode(token, secret, algorithms=[algorithm])
