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
| 2 ✅ | Jobs API | POST/GET/PATCH + Depends + validation |
| 3 ✅ | Database + upload | PostgreSQL + SQLAlchemy 2 + Alembic + multipart |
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
│   ├── alembic/       # DB migrations
│   ├── Dockerfile
│   ├── storage/       # uploaded files (local)
│   └── app/
│       ├── main.py    # App factory + router includes
│       ├── core/      # Config, database session
│       ├── api/       # Routes + deps (HTTP layer)
│       ├── schemas/   # Pydantic request/response models
│       ├── services/  # Business logic
│       ├── db/        # SQLAlchemy ORM models
│       └── models/    # Domain enums
├── frontend/          # (Phase 7)
└── README.md
```

## Quick start with Docker (recommended)

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

**Note:** Postgres is published on host port **5433** (container 5432) so it does not clash with a local Postgres on 5432.

```bash
# From repo root — infrastructure
docker compose up -d postgres

# From backend — migrate + run API on host
cd backend
source .venv/bin/activate
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Or full stack in Docker:

```bash
docker compose up -d --build
```

Verify:

```bash
docker compose ps
curl http://localhost:8000/health
```

Open:

- **Swagger UI**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health
- **Jobs API**: http://localhost:8000/api/v1/jobs

Stop: `docker compose down` · Reset DB: `docker compose down -v`

Full Docker docs: [`backend/docs/docker.md`](backend/docs/docker.md)

## Quick start without Docker (API only)

Postgres via Docker is still required for Step 3+.

```bash
docker compose up -d postgres
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi 'uvicorn[standard]' pydantic pydantic-settings sqlalchemy psycopg2-binary 'alembic>=1.16,<1.17' python-multipart
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Hands-on:
- Step 2: [`backend/docs/step2-hands-on.md`](backend/docs/step2-hands-on.md)
- Step 3: [`backend/docs/step3-database-upload.md`](backend/docs/step3-database-upload.md)

## Learning roadmap

### Step 1 — FastAPI foundations ✅
- App structure, routers, Pydantic models, `/docs`
- Django → FastAPI mapping in code comments

### Step 2 — Request/response patterns ✅
- POST bodies, query params, path params, validation errors
- Dependency injection (`Depends`)
- Jobs CRUD at `/api/v1/jobs`

### Step 3 — Database + file upload ✅
- SQLAlchemy `UploadJob`, Alembic migrations
- Postgres-backed `JobService`
- `POST /api/v1/jobs/{id}/upload` → `storage/raw/{id}/`

### Step 4 — Profiling & AI schema hints (in progress)
- Polars profiler: `GET /api/v1/jobs/{id}/profile`
- Guide: [`backend/docs/step4-profiling.md`](backend/docs/step4-profiling.md)
- Next: LLM column mapping suggestions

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
