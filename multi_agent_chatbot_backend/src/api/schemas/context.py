from typing import Any, Dict
from pydantic import BaseModel, Field


# PUBLIC_INTERFACE
class ContextUpdateRequest(BaseModel):
    """Request to update session context (metadata)."""
    session_id: str = Field(..., description="Session UUID")
    context: Dict[str, Any] = Field(default_factory=dict, description="Key-value context map to merge")


# PUBLIC_INTERFACE
class ContextResponse(BaseModel):
    """Response showing session context."""
    session_id: str
    context: Dict[str, Any]
