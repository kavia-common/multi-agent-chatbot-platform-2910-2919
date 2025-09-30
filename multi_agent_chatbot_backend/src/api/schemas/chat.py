from typing import List, Optional
from datetime import datetime

from pydantic import BaseModel, Field


# PUBLIC_INTERFACE
class ChatSendRequest(BaseModel):
    """Request to send a chat message."""
    message: str = Field(..., description="User message text")
    session_id: Optional[str] = Field(None, description="Existing session id; if omitted a session is created")
    title: Optional[str] = Field(None, description="Optional title used when creating a new session")
    preferred_agent_id: Optional[str] = Field(None, description="Optional preferred agent to respond")


# PUBLIC_INTERFACE
class ChatMessageOut(BaseModel):
    """Chat message as returned to client."""
    id: str
    sender_type: str
    sender_agent_id: Optional[str]
    content: str
    created_at: datetime


# PUBLIC_INTERFACE
class ChatSendResponse(BaseModel):
    """Response after sending a message, including assistant reply."""
    session_id: str
    messages: List[ChatMessageOut]
    sources: List[str] = []


# PUBLIC_INTERFACE
class ChatHistoryRequest(BaseModel):
    """Request to get history for a session."""
    session_id: str


# PUBLIC_INTERFACE
class ChatHistoryResponse(BaseModel):
    """Response containing chat history."""
    session_id: str
    messages: List[ChatMessageOut]
