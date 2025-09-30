from typing import List, Optional, Any
from datetime import datetime

from pydantic import BaseModel, Field


# PUBLIC_INTERFACE
class AgentOut(BaseModel):
    """Agent data returned to clients."""
    id: str = Field(..., description="Agent UUID")
    name: str
    description: Optional[str]
    role: Optional[str]
    model: Optional[str]
    temperature: float = 0.0
    config: Any = {}
    is_enabled: bool = True
    created_at: datetime
    updated_at: datetime


# PUBLIC_INTERFACE
class AgentListResponse(BaseModel):
    """List of agents."""
    agents: List[AgentOut]


# PUBLIC_INTERFACE
class AgentActionResponse(BaseModel):
    """Response indicating agent toggled."""
    id: str
    is_enabled: bool
