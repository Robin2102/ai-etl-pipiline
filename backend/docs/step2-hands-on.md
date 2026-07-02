# Step 2 — Hands-on exercises

Run the API:

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs

## 1. POST body validation

**POST** `/api/v1/jobs`

Valid body:

```json
{
  "name": "January bank feed",
  "description": "HDFC current account",
  "source_format": "csv"
}
```

Try invalid bodies in Swagger and read the 422 response:

- `"name": ""` → min length error
- `"source_format": "pdf"` → enum error

## 2. Query parameters

Create 3 jobs, then:

**GET** `/api/v1/jobs?skip=0&limit=2`

**GET** `/api/v1/jobs?status=draft`

## 3. Path parameters

Copy a job `id` from the create response.

**GET** `/api/v1/jobs/{job_id}`

Use a random UUID → **404** with `"detail": "Job ... not found"`

## 4. PATCH partial update

**PATCH** `/api/v1/jobs/{job_id}`

```json
{ "status": "configured" }
```

Only sent fields change; others stay the same.

## 5. Dependency injection (read the code)

| File | What to notice |
|------|----------------|
| `app/api/deps.py` | `JobServiceDep`, `PaginationDep` — reusable injected deps |
| `app/api/routes/jobs.py` | Handlers declare deps as parameters; FastAPI wires them |
| `app/services/job_service.py` | Business logic — no HTTP types here |

Django equivalent: thin view → service layer → (later) ORM.

## 6. curl equivalents

```bash
# Create
curl -s -X POST http://localhost:8000/api/v1/jobs \
  -H "Content-Type: application/json" \
  -d '{"name":"Test job","source_format":"csv"}' | python3 -m json.tool

# List
curl -s "http://localhost:8000/api/v1/jobs?limit=10" | python3 -m json.tool

# 404
curl -s -o /dev/null -w "%{http_code}\n" \
  http://localhost:8000/api/v1/jobs/00000000-0000-0000-0000-000000000000
```

## What's next (Step 3)

- PostgreSQL + SQLAlchemy models
- Replace in-memory `JobService` with real persistence
- Multipart file upload endpoint
