from typing import List, Dict, Any
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi as _get_openapi


OPENAPI_TAGS: List[Dict[str, Any]] = [
    {"name": "health", "description": "Health and meta endpoints"},
    {"name": "auth", "description": "User registration and authentication"},
    {"name": "agents", "description": "Agent listing and activation/deactivation"},
    {"name": "chat", "description": "Chat endpoints for sending messages and retrieving history"},
    {"name": "documents", "description": "RAG document upload and query"},
    {"name": "context", "description": "Model context protocol endpoints"},
]


# PUBLIC_INTERFACE
def get_openapi_schema(app: FastAPI) -> Dict[str, Any]:
    """Returns the OpenAPI schema for the provided FastAPI app."""
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = _get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    app.openapi_schema = openapi_schema
    return app.openapi_schema
