# Multi-Agent Chatbot Database (PostgreSQL)

This container provides the PostgreSQL schema and setup for the multi-agent chatbot backend (FastAPI). It includes:

- SQL schema for users, agents, chat sessions, chat messages, documents, and document chunks (RAG)
- Seed data for quick bootstrapping
- Connection readiness notes for the FastAPI backend
- Environment variables example

## Tables Overview

- users: Authentication users
- agents: Configurable agent definitions and metadata
- chat_sessions: A conversation session (thread) for a user and optionally a primary agent
- chat_messages: Messages within a session (from user or an agent)
- documents: Top-level documents for retrieval
- document_chunks: Chunked representations for vector/RAG indexing
- message_documents: Join table mapping messages to documents used for responses (traceability)
- api_keys (optional): Per-user API keys (extensible)

## Getting Started

1) Ensure a PostgreSQL instance is available.

2) Create the database (if needed):
   createdb <DATABASE_NAME>

3) Apply schema:
   psql "$DATABASE_URL" -f ./schema.sql

4) Seed minimal data:
   psql "$DATABASE_URL" -f ./seed.sql

Note: Replace $DATABASE_URL with the actual connection string or set env vars from .env.example.

## Environment Variables

Copy .env.example to your backend .env and set the values. The backend should use these variables for connecting via SQLAlchemy/asyncpg/psycopg:
- POSTGRES_HOST
- POSTGRES_PORT
- POSTGRES_DB
- POSTGRES_USER
- POSTGRES_PASSWORD
- DATABASE_URL (optional convenience, takes precedence if set)

DATABASE_URL format:
postgresql+psycopg://<user>:<password>@<host>:<port>/<db>

## Backend Integration Notes (FastAPI)

- Use SQLAlchemy or psycopg with DATABASE_URL. Recommended SQLAlchemy URL:
  postgresql+psycopg://user:pass@host:5432/dbname

- Suggested minimal SQLAlchemy setup snippet:

  from sqlalchemy import create_engine
  from sqlalchemy.orm import sessionmaker

  # PUBLIC_INTERFACE
  def get_database_url_from_env():
      "Returns database URL using environment variables if DATABASE_URL is not set."
      import os
      url = os.getenv("DATABASE_URL")
      if url:
          return url
      host = os.getenv("POSTGRES_HOST", "localhost")
      port = os.getenv("POSTGRES_PORT", "5432")
      db = os.getenv("POSTGRES_DB", "chatdb")
      user = os.getenv("POSTGRES_USER", "chatuser")
      pwd = os.getenv("POSTGRES_PASSWORD", "changeme")
      return f"postgresql+psycopg://{user}:{pwd}@{host}:{port}/{db}"

  DATABASE_URL = get_database_url_from_env()
  engine = create_engine(DATABASE_URL, pool_pre_ping=True)
  SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

  # Dependency
  # PUBLIC_INTERFACE
  def get_db():
      "Yields a SQLAlchemy session."
      db = SessionLocal()
      try:
          yield db
      finally:
          db.close()

- Migrations: You can later integrate Alembic. This initial version uses plain SQL.

## Indices and Performance

- indices on user email, agents(name), chat_sessions(user_id, created_at), chat_messages(session_id, created_at)
- GIN/ivfflat vector index can be added later for document_chunks.embedding depending on the chosen vector extension (pgvector).

## Compliance and Security

- Passwords are stored as password_hash (never plaintext).
- API keys table stores hashed keys (api_key_hash), not the raw key.
- Apply least-privilege DB user for the application.

