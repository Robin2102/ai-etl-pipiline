# AI-Powered ETL Pipeline

Learn **FastAPI** by building an ETL platform with AI-assisted column mapping, schema inference, and pipeline configuration.

Inspired by production ETL patterns (upload → profile → transform → load) but with **AI as a first-class feature**, not an afterthought.

## How this differs from a generic recon ETL

| Area | Typical ETL (e.g. ReconSyde-style) | This project |
|------|-----------------------------------|--------------|
| Column mapping | Rules + templates + optional LLM | **AI-first**: suggest mappings, explain choices, refine via chat |
| Pipeline design | Visual workbench of operators | Workbench **plus** natural-language step generation |
| Profiling | DuckDB stats | Stats **plus** LLM summaries of data quality issues |
| Learning curve | Full stack on day 1 | **Step-by-step**: one concept per phase |

## Stack (phased — we add layers as you learn)

| Phase | Layer | Technology |
|-------|-------|------------|
| 1 ✅ | API | FastAPI + Uvicorn + Pydantic v2 |
| 2 ✅ | Jobs API (in-memory) | POST/GET/PATCH + Depends + validation |
| 3 | Database | PostgreSQL + SQLAlchemy 2 + Alembic |
| 4 | Files & engine | Polars + Parquet on disk |
| 5 | Async jobs | Celery + Redis |
| 6 | AI | OpenAI / local LLM for mapping & NL pipeline |
| 7 | Frontend | React or Angular (your choice) |
| 8 | Deploy | Docker Compose ✅ (postgres, redis, api) |

## Repository layout

```
ai-etl-pipeline/
├── docker-compose.yml # Postgres + Redis + API
├── backend/
│   ├── Dockerfile
│   └── app/
│       ├── main.py    # App factory + router includes
│       ├── core/      # Config, shared utilities
│       ├── api/       # Routes + deps (HTTP layer)
│       ├── schemas/   # Pydantic request/response models
│       ├── services/  # Business logic
│       └── models/    # Domain enums (ORM models in Step 3)
├── frontend/          # (Phase 7)
└── README.md
```

## Quick start with Docker (recommended)

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
# From repo root
docker compose up -d --build

# Verify
docker compose ps
curl http://localhost:8000/health
```

Open:

- **Swagger UI**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health
- **Jobs API**: http://localhost:8000/api/v1/jobs

Stop: `docker compose down` · Reset DB: `docker compose down -v`

Full Docker docs: [`backend/docs/docker.md`](backend/docs/docker.md)

## Quick start without Docker

```bash
cd backend
python3.11 -m venv .venv   # 3.11+ recommended (3.9+ works)
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open:

- **Swagger UI**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health
- **Jobs API**: http://localhost:8000/api/v1/jobs

Hands-on exercises: [`backend/docs/step2-hands-on.md`](backend/docs/step2-hands-on.md)

## Learning roadmap

### Step 1 — FastAPI foundations ✅
- App structure, routers, Pydantic models, `/docs`
- Django → FastAPI mapping in code comments

### Step 2 — Request/response patterns ✅
- POST bodies, query params, path params, validation errors
- Dependency injection (`Depends`) — FastAPI's superpower vs Django middleware
- In-memory `JobService` + CRUD at `/api/v1/jobs`

### Step 3 — File upload + job model (next)
- Multipart upload, store raw files, create `UploadJob` in PostgreSQL

### Step 4 — Profiling & AI schema hints
- Polars/DuckDB profiling endpoint
- LLM suggests column types and canonical field names

### Step 5 — Transform pipeline
- Sanitisation rules, dedup, operator chain (saved as JSON config)

### Step 6 — Async execution
- Celery worker runs the pipeline; API polls job status

### Step 7 — Frontend workbench
- Upload UI, configure columns, AI chat panel, run & results

## Django → FastAPI cheat sheet

| Django | FastAPI |
|--------|---------|
| `urls.py` + `path()` | `APIRouter` + `@router.get/post` |
| DRF `Serializer` | Pydantic `BaseModel` |
| `settings.py` | `pydantic-settings` `BaseSettings` |
| Class-based views | Functions (or classes if you prefer) |
| ORM in views | Thin routes → `services/` layer |
| Admin | Swagger at `/docs` |
| Middleware | Dependencies + middleware classes |
