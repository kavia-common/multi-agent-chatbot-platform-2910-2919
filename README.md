# multi-agent-chatbot-platform-2910-2919

This workspace contains the FastAPI backend and the PostgreSQL database schema for the multi-agent chatbot.

Database setup is located at: multi_agent_chatbot_backend/../multi_agent_chatbot_database

Quick start for DB:
- Ensure PostgreSQL is running and a database exists
- Create schema:
  psql "$DATABASE_URL" -f multi_agent_chatbot_database/schema.sql
- Seed data:
  psql "$DATABASE_URL" -f multi_agent_chatbot_database/seed.sql

Environment variables example: see multi_agent_chatbot_database/.env.example

Backend can connect using SQLAlchemy URL format:
postgresql+psycopg://user:password@host:5432/dbname