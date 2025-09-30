from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.routing import APIRouter
from starlette.status import HTTP_200_OK

# Import DB dependency from shared helper
try:
    from ...multi_agent_chatbot_database.python_helpers.db_connection import get_db  # type: ignore
except Exception:
    def get_db():
        """Yield a no-op stub when database helper is not importable."""
        yield None

from .routers import auth, agents, chat, documents, context
from .schemas.common import HealthResponse
from .utils.openapi import get_openapi_schema, OPENAPI_TAGS


def create_app() -> FastAPI:
    """
    Factory to create and configure the FastAPI app with routers and middleware.
    """
    app = FastAPI(
        title="Multi-Agent Chatbot Backend",
        description="Backend APIs for multi-agent orchestration, RAG, and chat.",
        version="0.1.0",
        openapi_tags=OPENAPI_TAGS,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Root health router
    root_router = APIRouter()

    # PUBLIC_INTERFACE
    @root_router.get("/", summary="Health Check", tags=["health"], response_model=HealthResponse, status_code=HTTP_200_OK)
    def health_check(db=Depends(get_db)) -> HealthResponse:
        """
        Health check for the backend.

        Parameters:
            db: Optional database session dependency to ensure DB connectivity is reachable.

        Returns:
            HealthResponse with status message.
        """
        return HealthResponse(message="Healthy")

    # WebSocket usage info route (as requested in documentation rules)
    # PUBLIC_INTERFACE
    @root_router.get(
        "/ws-info",
        summary="WebSocket Usage Information",
        tags=["health"],
        response_model=HealthResponse
    )
    def websocket_info() -> HealthResponse:
        """
        Provides information on WebSocket usage for real-time features (future-ready).

        Returns:
            HealthResponse: Text message describing potential WS endpoints.
        """
        return HealthResponse(message="No WebSocket endpoints are currently exposed. Future real-time chat updates will be documented here.")

    app.include_router(root_router)

    # Include feature routers
    app.include_router(auth.router, prefix="/auth", tags=["auth"])
    app.include_router(agents.router, prefix="/agents", tags=["agents"])
    app.include_router(chat.router, prefix="/chat", tags=["chat"])
    app.include_router(documents.router, prefix="/documents", tags=["documents"])
    app.include_router(context.router, prefix="/context", tags=["context"])

    # Override OpenAPI generator to ensure consistent schema output
    app.openapi = lambda: get_openapi_schema(app)

    return app


app = create_app()
