-- Seed data for quick start (use in development only)

-- Upsert helper using ON CONFLICT for known unique keys

-- Users
INSERT INTO users (id, email, display_name, password_hash, is_admin)
VALUES
  ('00000000-0000-0000-0000-000000000001', 'admin@example.com', 'Admin', '$2b$12$somesaltedhashplaceholder', TRUE),
  ('00000000-0000-0000-0000-000000000002', 'user@example.com', 'Example User', '$2b$12$somesaltedhashplaceholder', FALSE)
ON CONFLICT (email) DO UPDATE
SET display_name = EXCLUDED.display_name;

-- Agents
INSERT INTO agents (id, name, description, role, model, temperature, config, created_by)
VALUES
  ('00000000-0000-0000-0000-000000000011', 'orchestrator', 'Main orchestrator agent', 'system_orchestrator', 'gpt-4o-mini', 0.000, '{}'::jsonb, '00000000-0000-0000-0000-000000000001'),
  ('00000000-0000-0000-0000-000000000012', 'retriever', 'Retrieval agent for RAG', 'retriever', 'gpt-4o-mini', 0.000, '{"top_k":5}'::jsonb, '00000000-0000-0000-0000-000000000001')
ON CONFLICT (name) DO UPDATE
SET description = EXCLUDED.description,
    role = EXCLUDED.role,
    model = EXCLUDED.model,
    temperature = EXCLUDED.temperature,
    config = EXCLUDED.config;

-- Chat session
INSERT INTO chat_sessions (id, user_id, title, primary_agent_id, metadata)
VALUES
  ('00000000-0000-0000-0000-000000000021', '00000000-0000-0000-0000-000000000002', 'Welcome Session', '00000000-0000-0000-0000-000000000011', '{}'::jsonb)
ON CONFLICT (id) DO NOTHING;

-- Chat messages
INSERT INTO chat_messages (id, session_id, sender_type, sender_agent_id, content, tokens, metadata)
VALUES
  ('00000000-0000-0000-0000-000000000031', '00000000-0000-0000-0000-000000000021', 'system', '00000000-0000-0000-0000-000000000011', 'Welcome to the multi-agent chatbot!', NULL, '{}'::jsonb),
  ('00000000-0000-0000-0000-000000000032', '00000000-0000-0000-0000-000000000021', 'user', NULL, 'Hello, what can you do?', NULL, '{}'::jsonb),
  ('00000000-0000-0000-0000-000000000033', '00000000-0000-0000-0000-000000000021', 'agent', '00000000-0000-0000-0000-000000000011', 'I can coordinate multiple specialized agents and retrieve documents to assist you.', NULL, '{}'::jsonb)
ON CONFLICT (id) DO NOTHING;

-- Documents
INSERT INTO documents (id, user_id, title, source, uri, tags, metadata)
VALUES
  ('00000000-0000-0000-0000-000000000041', '00000000-0000-0000-0000-000000000001', 'Project Overview', 'upload', '/docs/overview.md', ARRAY['project','overview'], '{}'::jsonb)
ON CONFLICT (id) DO NOTHING;

-- Document chunks (without embeddings for now)
INSERT INTO document_chunks (id, document_id, chunk_index, text, embedding, metadata)
VALUES
  ('00000000-0000-0000-0000-000000000051', '00000000-0000-0000-0000-000000000041', 0, 'This project implements a multi-agent chatbot system with RAG.', NULL, '{}'::jsonb),
  ('00000000-0000-0000-0000-000000000052', '00000000-0000-0000-0000-000000000041', 1, 'It includes frontend (Angular), backend (FastAPI), and a PostgreSQL database.', NULL, '{}'::jsonb)
ON CONFLICT (id) DO NOTHING;

-- Message to document mapping
INSERT INTO message_documents (message_id, document_id, relevance)
VALUES
  ('00000000-0000-0000-0000-000000000033', '00000000-0000-0000-0000-000000000041', 0.850)
ON CONFLICT (message_id, document_id) DO NOTHING;
