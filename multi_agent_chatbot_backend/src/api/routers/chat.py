from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..schemas.chat import ChatSendRequest, ChatMessageOut, ChatSendResponse, ChatHistoryRequest, ChatHistoryResponse
from ..utils.deps import get_db_dep, get_current_user
from ..services.orchestrator import Orchestrator

router = APIRouter()


def _ensure_session(db: Session, user_id: str, session_id: Optional[str], title: Optional[str]) -> str:
    if session_id:
        # Validate session belongs to user
        stmt = text("SELECT id FROM chat_sessions WHERE id = :sid AND user_id = :uid")
        row = db.execute(stmt, {"sid": session_id, "uid": user_id}).first()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
        return session_id
    else:
        stmt = text("""
            INSERT INTO chat_sessions (user_id, title, metadata)
            VALUES (:uid, :title, '{}'::jsonb)
            RETURNING id
        """)
        row = db.execute(stmt, {"uid": user_id, "title": title or "New Chat"}).first()
        db.commit()
        return str(row[0])


def _insert_message(db: Session, session_id: str, sender_type: str, content: str, sender_agent_id: Optional[str] = None) -> str:
    stmt = text("""
        INSERT INTO chat_messages (session_id, sender_type, sender_agent_id, content, metadata)
        VALUES (:sid, :stype, :aid, :content, '{}'::jsonb)
        RETURNING id
    """)
    row = db.execute(stmt, {"sid": session_id, "stype": sender_type, "aid": sender_agent_id, "content": content}).first()
    db.commit()
    return str(row[0])


def _get_history(db: Session, user_id: str, session_id: str) -> List[ChatMessageOut]:
    # Validate ownership
    own = text("SELECT 1 FROM chat_sessions WHERE id = :sid AND user_id = :uid")
    if not db.execute(own, {"sid": session_id, "uid": user_id}).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    stmt = text("""
        SELECT id, sender_type, sender_agent_id, content, created_at
        FROM chat_messages
        WHERE session_id = :sid
        ORDER BY created_at ASC
    """)
    rows = db.execute(stmt, {"sid": session_id}).mappings().all()
    return [ChatMessageOut(
        id=str(r["id"]),
        sender_type=r["sender_type"],
        sender_agent_id=str(r["sender_agent_id"]) if r["sender_agent_id"] else None,
        content=r["content"],
        created_at=r["created_at"],
    ) for r in rows]


# PUBLIC_INTERFACE
@router.post("/send", summary="Send a chat message", response_model=ChatSendResponse)
def send_message(payload: ChatSendRequest, db: Session = Depends(get_db_dep), user=Depends(get_current_user)) -> ChatSendResponse:
    """
    Sends a user message, runs orchestration with active agents and RAG, and returns the assistant response.

    Parameters:
        payload: ChatSendRequest with message content, session_id (optional), and agent selection (optional).
        db: SQLAlchemy session.
        user: Current authenticated user.

    Returns:
        ChatSendResponse with session_id, messages (including assistant reply), and optional sources.
    """
    session_id = _ensure_session(db, user["id"], payload.session_id, payload.title)

    # Save user message
    _insert_message(db, session_id, "user", payload.message)

    # Orchestrate a response (stubbed logic with basic retrieval and echo)
    orchestrator = Orchestrator(db=db, user_id=user["id"])
    assistant_text, used_agent_id, sources = orchestrator.generate_reply(session_id=session_id, user_message=payload.message, preferred_agent_id=payload.preferred_agent_id)

    # Save agent response
    _insert_message(db, session_id, "agent", assistant_text, sender_agent_id=used_agent_id)

    messages = _get_history(db, user["id"], session_id)
    return ChatSendResponse(session_id=session_id, messages=messages, sources=sources)


# PUBLIC_INTERFACE
@router.post("/history", summary="Get chat history", response_model=ChatHistoryResponse)
def get_history(payload: ChatHistoryRequest, db: Session = Depends(get_db_dep), user=Depends(get_current_user)) -> ChatHistoryResponse:
    """
    Fetch messages for a given session.

    Parameters:
        payload: ChatHistoryRequest with session_id.
        db: SQLAlchemy session.
        user: Current authenticated user.

    Returns:
        ChatHistoryResponse with messages array.
    """
    messages = _get_history(db, user["id"], payload.session_id)
    return ChatHistoryResponse(session_id=payload.session_id, messages=messages)
