from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text

from .rag import naive_search_chunks


class Orchestrator:
    """
    Minimal orchestrator to select an agent and produce a stubbed response.
    Integrates with RAG naive search to cite documents.
    """

    def __init__(self, db: Session, user_id: str):
        self.db = db
        self.user_id = user_id

    def _select_agent(self, preferred_agent_id: Optional[str]) -> Optional[str]:
        if preferred_agent_id:
            stmt = text("SELECT id FROM agents WHERE id = :id AND is_enabled = TRUE")
            row = self.db.execute(stmt, {"id": preferred_agent_id}).first()
            if row:
                return preferred_agent_id
        # fallback: orchestrator agent if enabled
        stmt = text("SELECT id FROM agents WHERE name = 'orchestrator' AND is_enabled = TRUE")
        row = self.db.execute(stmt).first()
        if row:
            return str(row[0])
        # any enabled agent
        stmt = text("SELECT id FROM agents WHERE is_enabled = TRUE ORDER BY created_at LIMIT 1")
        row = self.db.execute(stmt).first()
        return str(row[0]) if row else None

    # PUBLIC_INTERFACE
    def generate_reply(self, session_id: str, user_message: str, preferred_agent_id: Optional[str] = None) -> Tuple[str, Optional[str], List[str]]:
        """
        Generate a reply text using a selected agent and naive RAG.

        Returns:
            assistant_text, used_agent_id, sources (document titles or URIs)
        """
        used_agent_id = self._select_agent(preferred_agent_id)
        # naive retrieval to collect sources
        hits = naive_search_chunks(self.db, user_id=self.user_id, query=user_message, top_k=3)
        sources = []
        for h in hits:
            # prioritize title or uri in sources
            if h.title:
                sources.append(h.title)
            else:
                sources.append(f"{h.document_id}#{h.chunk_index}")
        sources = list(dict.fromkeys(sources))  # dedupe

        # very simple "response"
        cite = ""
        if sources:
            cite = " Sources: " + "; ".join(sources)
        assistant_text = f"I received your message: '{user_message}'.{cite}"
        return assistant_text, used_agent_id, sources
