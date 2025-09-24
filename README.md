# InsightSphere — Microservices Stack (Phase 2–4 Scaffold)

This repository contains a working scaffold for InsightSphere's microservices:

- ingestion-service (FastAPI): POST /ingest publishes jobs to RabbitMQ
- rag-service (FastAPI): POST /query answers using RAG against ChromaDB
- rag-worker: background consumer that clones repos, chunks, embeds, and writes to Chroma
- user-service (FastAPI): basic /register and /login with JWT (PostgreSQL)

A separate Phase 1 CLI lives in `insightsphere_cli/` for local RAG validation.

## Prerequisites
- Docker + Docker Compose
- OpenAI API key (or an OpenAI-compatible endpoint) for the RAG service

## Quickstart

1) Create env file
```
cp .env.example .env
```
Edit `.env` and set at least `OPENAI_API_KEY`. Optionally adjust Postgres, RabbitMQ, `CHROMA_DIR`, `EMBED_MODEL`, and JWT settings.

2) Build & run the stack
```
docker compose --env-file .env up --build
```
Services:
- RabbitMQ: http://localhost:15672 (guest/guest)
- ingestion-service API: http://localhost:8001
- rag-service API: http://localhost:8002
- user-service API: http://localhost:8003

3) Test user auth (user-service)
```bash
# Register
curl -X POST http://localhost:8003/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Passw0rd!"}'

# Login (OAuth2 form)
curl -X POST http://localhost:8003/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=Passw0rd!"
```

4) Enqueue an ingestion job (ingestion-service)
```bash
curl -X POST http://localhost:8001/ingest \
  -H "Content-Type: application/json" \
  -d '{"repo_url":"https://github.com/<owner>/<repo>.git","branch":"main","user_id":"1"}'
```
Watch `rag-worker` logs in compose output as it clones, chunks, and embeds.

5) Query the codebase (rag-service)
```bash
curl -X POST http://localhost:8002/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Where is the authentication logic?","collection":"insightsphere_codebase","top_k":6,"temperature":0.1}'
```

## Notes
- The worker indexes into `insightsphere_codebase` by default. Extend the ingestion payload/worker to set per-repo collections.
- Chroma persists to the `chromadata` Docker volume, mounted at `CHROMA_DIR` inside the container (default `/data/chroma`).
- Ensure the same `EMBED_MODEL` is used across ingestion and RAG.

## Phase 1 CLI (local)
See `insightsphere_cli/README.md` for instructions to ingest a local folder and query interactively without Docker.

## Next Steps
- Add `/status/{job_id}` tracking (Redis or Postgres) in ingestion-service
- Enforce JWT on APIs and map users→collections
- Add .gitignore-aware filtering and language-aware chunkers
- CI/CD with GitHub Actions per service (test, build, push, deploy)
