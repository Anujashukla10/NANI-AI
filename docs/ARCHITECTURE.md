# Architecture
React/TypeScript browser → FastAPI REST → SQLAlchemy → SQLite local or PostgreSQL using DATABASE_URL.
Practice has many Sources and KnowledgeChunks. Stories store independent publication/research consent and pending moderation. SurveyMetric stores anonymized aggregate findings. EvalCase stores questions and expected source references.
Pipeline: research/source text → overlapping chunks → optional multilingual embeddings → lexical/semantic retrieval → evidence threshold/abstention → optional LLM with retrieved context → UI shows answer, passages, source IDs/metadata and disclaimer.
Admin shared-key header is a prototype control. Production should use proper user accounts/roles, managed secrets, rate limiting, audit logs, backups, and privacy review.
