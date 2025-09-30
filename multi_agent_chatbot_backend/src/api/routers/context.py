from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..schemas.context import ContextUpdateRequest, ContextResponse
from ..utils.deps import get_db_dep, get_current_user

router = APIRouter()


def _get_session_metadata(db: Session, user_id: str, session_id: str) -> Dict[str, Any]:
    stmt = text("SELECT metadata FROM chat_sessions WHERE id = :sid AND user_id = :uid")
    row = db.execute(stmt, {"sid": session_id, "uid": user_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return row["metadata"] or {}


def _update_session_metadata(db: Session, user_id: str, session_id: str, new_meta: Dict[str, Any]):
    stmt = text("""
        UPDATE chat_sessions
        SET metadata = :meta
        WHERE id = :sid AND user_id = :uid
        RETURNING id
    """)
    row = db.execute(stmt, {"meta": new_meta, "sid": session_id, "uid": user_id}).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    db.commit()


# PUBLIC_INTERFACE
@router.post("/update", summary="Update session context", response_model=ContextResponse)
def update_context(payload: ContextUpdateRequest, db: Session = Depends(get_db_dep), user=Depends(get_current_user)) -> ContextResponse:
    """
    Merge provided context into the session's metadata.

    Parameters:
        payload: ContextUpdateRequest with session_id and context dict.
        db: SQLAlchemy session.
        user: Current authenticated user.

    Returns:
        ContextResponse with updated context.
    """
    meta = _get_session_metadata(db, user["id"], payload.session_id)
    meta.update(payload.context or {})
    _update_session_metadata(db, user["id"], payload.session_id, meta)
    return ContextResponse(session_id=payload.session_id, context=meta)


# PUBLIC_INTERFACE
@router.get("/get", summary="Get session context", response_model=ContextResponse)
def get_context(session_id: str, db: Session = Depends(get_db_dep), user=Depends(get_current_user)) -> ContextResponse:
    """
    Get the current context (metadata) for a session.

    Parameters:
        session_id: Session UUID string.
        db: SQLAlchemy session.
        user: Current authenticated user.

    Returns:
        ContextResponse with current context.
    """
    meta = _get_session_metadata(db, user["id"], session_id)
    return ContextResponse(session_id=session_id, context=meta)
