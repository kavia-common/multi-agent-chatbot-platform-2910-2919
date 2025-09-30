from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..schemas.agents import AgentOut, AgentListResponse, AgentActionResponse
from ..utils.deps import get_db_dep, get_current_user_optional

router = APIRouter()


def _list_agents(db: Session) -> List[AgentOut]:
    stmt = text("""
        SELECT id, name, description, role, model, temperature, config, is_enabled, created_at, updated_at
        FROM agents
        ORDER BY name ASC
    """)
    rows = db.execute(stmt).mappings().all()
    return [AgentOut(**{
        "id": str(r["id"]),
        "name": r["name"],
        "description": r["description"],
        "role": r["role"],
        "model": r["model"],
        "temperature": float(r["temperature"]) if r["temperature"] is not None else 0.0,
        "config": r["config"] or {},
        "is_enabled": r["is_enabled"],
        "created_at": r["created_at"],
        "updated_at": r["updated_at"],
    }) for r in rows]


# PUBLIC_INTERFACE
@router.get("/list", summary="List agents", response_model=AgentListResponse)
def list_agents(db: Session = Depends(get_db_dep), _user=Depends(get_current_user_optional)) -> AgentListResponse:
    """
    Returns the list of available agents.

    Parameters:
        db: SQLAlchemy session.

    Returns:
        AgentListResponse containing agents.
    """
    agents = _list_agents(db)
    return AgentListResponse(agents=agents)


def _toggle_agent(db: Session, agent_id: str, enabled: bool):
    stmt = text("UPDATE agents SET is_enabled = :enabled WHERE id = :id RETURNING id, is_enabled")
    row = db.execute(stmt, {"enabled": enabled, "id": agent_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    db.commit()
    return row


# PUBLIC_INTERFACE
@router.post("/activate/{agent_id}", summary="Activate an agent", response_model=AgentActionResponse)
def activate_agent(agent_id: str, db: Session = Depends(get_db_dep)) -> AgentActionResponse:
    """
    Activate agent by id.

    Parameters:
        agent_id: UUID string of the agent.
        db: SQLAlchemy session.

    Returns:
        AgentActionResponse indicating new state.
    """
    row = _toggle_agent(db, agent_id, True)
    return AgentActionResponse(id=str(row["id"]), is_enabled=row["is_enabled"])


# PUBLIC_INTERFACE
@router.post("/deactivate/{agent_id}", summary="Deactivate an agent", response_model=AgentActionResponse)
def deactivate_agent(agent_id: str, db: Session = Depends(get_db_dep)) -> AgentActionResponse:
    """
    Deactivate agent by id.

    Parameters:
        agent_id: UUID string.
        db: SQLAlchemy session.

    Returns:
        AgentActionResponse indicating new state.
    """
    row = _toggle_agent(db, agent_id, False)
    return AgentActionResponse(id=str(row["id"]), is_enabled=row["is_enabled"])
