# Multi-Agent Chatbot Backend (FastAPI)

This backend provides APIs for:
- Authentication (JWT)
- Agent orchestration (list/activate/deactivate)
- Chat (send/history)
- RAG documents (upload/query)
- Model context protocol (session context update/get)

It integrates with the PostgreSQL database provided in ../multi_agent_chatbot_database.

## Quick Start

1) Create and seed the database (see ../multi_agent_chatbot_database/README.md). Ensure DATABASE_URL or POSTGRES_* env vars are set.

2) Install dependencies:
   pip install -r requirements.txt

3) Run the server:
   uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

4) Docs:
   http://localhost:8000/docs

## Environment Variables

- DATABASE_URL (or POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD)
- JWT_SECRET
- JWT_ALGORITHM (default HS256)
- JWT_EXPIRE_MINUTES (default 60)

You may create a .env file at the repository root; the DB helper reads os.environ directly.

## Auth

- POST /auth/register
  Body: { email, password, display_name? }
  Response: { id, email, display_name, is_active, is_admin, access_token, token_type }

- POST /auth/login
  Form: username=email, password=password
  Response: { access_token, token_type }

Use the returned access_token as Bearer token for subsequent requests.

## Agents

- GET /agents/list
- POST /agents/activate/{id}
- POST /agents/deactivate/{id}

## Chat

- POST /chat/send
  Body: { message, session_id?, title?, preferred_agent_id? }
  Response: { session_id, messages[], sources[] }

- POST /chat/history
  Body: { session_id }
  Response: { session_id, messages[] }

## Documents (RAG)

- POST /documents/upload (multipart/form-data)
  Fields: title (text), file (file), source? (text), uri? (text), tags? (text: comma-separated)

- POST /documents/query
  Body: { query, top_k? }
  Response: { results: [{ document_id, chunk_index, text, title?, score }] }

Note: Retrieval is naive (ILIKE) for this starter. Replace with pgvector or external vector DB later.

## Context

- POST /context/update
  Body: { session_id, context: { ... } }

- GET /context/get?session_id=...

The session metadata is a flexible JSON field serving as Model Context Protocol storage.

## OpenAPI

Regenerate `interfaces/openapi.json`:
   python -m src.api.generate_openapi
