# Docker setup

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

## Services

| Service  | Port | Purpose                          |
|----------|------|----------------------------------|
| `api`    | 8000 | FastAPI (uvicorn, hot reload)    |
| `postgres` | **5433**→5432 | PostgreSQL 16 (host 5433) |
| `redis`  | 6379 | Celery broker (Step 6)           |

Default credentials (dev only):

- Postgres user / password / database: `etl` / `etl` / `ai_etl`
- Connection from host: `postgresql://etl:etl@localhost:5433/ai_etl`

## Option A — Full stack in Docker (recommended to start)

From the repo root:

```bash
docker compose up -d --build
```

Verify:

```bash
docker compose ps
curl http://localhost:8000/health
open http://localhost:8000/docs
```

View logs:

```bash
docker compose logs -f api
```

Stop:

```bash
docker compose down
```

Wipe database and storage volumes:

```bash
docker compose down -v
```

## Option B — DB/Redis in Docker, API on host

Useful when debugging Python in your IDE:

```bash
# Start infrastructure only
docker compose up -d postgres redis

# In another terminal
cd backend
cp .env.example .env
# DATABASE_URL should use localhost:5433
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi 'uvicorn[standard]' pydantic pydantic-settings sqlalchemy psycopg2-binary 'alembic>=1.16,<1.17' python-multipart
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

`.env` points `DATABASE_URL` at `localhost:5433` (Docker port mapping).

## Rebuild after dependency changes

If you edit `requirements.txt`:

```bash
docker compose up -d --build api
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Port 5432 or 8000 already in use | Stop local Postgres/other services, or change ports in `docker-compose.yml` |
| `api` exits immediately | `docker compose logs api` |
| Postgres not ready | Wait for healthcheck: `docker compose ps` should show `(healthy)` |
| Code changes not reflected | Ensure `./backend/app` volume mount is present (default in compose file) |
