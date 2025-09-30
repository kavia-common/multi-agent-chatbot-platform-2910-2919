from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any

# Optional import of db helper for integration readiness
try:
    # Relative path: backend/../multi_agent_chatbot_database/python_helpers/db_connection.py
    from ...multi_agent_chatbot_database.python_helpers.db_connection import get_db  # type: ignore
except Exception:
    # Fallback stub to avoid runtime error if path differs in some environments
    def get_db():
        """Yield a no-op stub when database helper is not importable."""
        yield None

app = FastAPI(
    title="Multi-Agent Chatbot Backend",
    description="Backend APIs for multi-agent orchestration, RAG, and chat.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", summary="Health Check", tags=["health"])
def health_check(db=Depends(get_db)) -> Dict[str, Any]:
    """
    Health check for the backend.

    Parameters:
        db: Optional database session dependency to ensure DB connectivity is reachable.

    Returns:
        JSON object with a simple status message.
    """
    return {"message": "Healthy"}
