from pydantic import BaseModel, Field, EmailStr
from typing import Optional


# PUBLIC_INTERFACE
class RegisterRequest(BaseModel):
    """Payload for registering a new user."""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., min_length=6, description="User password")
    display_name: Optional[str] = Field(None, description="Optional display name")


# PUBLIC_INTERFACE
class RegisterResponse(BaseModel):
    """Response after user registration."""
    id: str
    email: EmailStr
    display_name: Optional[str]
    is_active: bool
    is_admin: bool
    access_token: str
    token_type: str


# PUBLIC_INTERFACE
class LoginResponse(BaseModel):
    """Response for successful login."""
    access_token: str
    token_type: str


# PUBLIC_INTERFACE
class TokenPayload(BaseModel):
    """Decoded JWT payload."""
    sub: str
    email: EmailStr
