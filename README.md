<<<<<<< HEAD
# Hospital AI Dashboard

Production-ready foundation for a **Hospital Management + AI Automation SaaS** platform. This phase establishes modular frontend, backend, and infrastructure layers — business features are intentionally deferred.

## Architecture

```
Next.js UI (src/)
    ↓ API client (src/lib, src/services)
FastAPI backend (backend/app/api)
    ↓ Service layer (backend/app/services)
Repository layer (backend/app/repositories)
    ↓
PostgreSQL (+ pgvector-ready)

Async path:
FastAPI → Redis → Celery worker → Reports / AI processing
```

### Frontend (`src/`)

| Layer | Purpose |
|-------|---------|
| `app/` | App Router pages and layouts |
| `components/` | Reusable UI (shadcn/ui) and layout |
| `features/` | Feature modules (health, dashboard, ask-ai) |
| `services/` | API integration — no business logic in components |
| `stores/` | Zustand global state |
| `hooks/` | TanStack Query hooks |
| `lib/` | API client, utilities |
| `types/` | Shared TypeScript types |
| `config/` / `constants/` | Environment and route constants |

### Backend (`backend/app/`)

| Layer | Purpose |
|-------|---------|
| `api/v1/` | Versioned REST endpoints (`/api/v1`) |
| `core/` | Config, logging, errors, DB, middleware |
| `models/` | SQLModel domain entities |
| `schemas/` | Pydantic request/response schemas |
| `services/` | Business logic |
| `repositories/` | Data access abstractions |
| `workers/` | Celery background jobs |
| `ai/` | Provider-agnostic LLM abstraction |
| `reports/` | Report generation scaffold |

## Domain Models

User, Role, Permission, Hospital, Department, Doctor, Patient, Appointment, Admission, Bed, LaboratoryOrder, LaboratoryResult, Medicine, Prescription, BillingRecord, Report, Notification, AuditLog, and `KnowledgeDocument` (RAG-ready).

Unimplemented endpoints return explicit `not_implemented` placeholders — no mock production data.

## Authentication and Authorization

Authentication uses opaque, server-side sessions. Only the session identifier is sent in a `Secure`/`HttpOnly` cookie in production; session records store a SHA-256 token hash. State-changing requests also require the non-HttpOnly CSRF cookie value in `X-CSRF-Token`. Passwords use bcrypt, password reset tokens are one-time and time-limited, and login failures are rate-limited per IP and email key.

The included limiter is an in-process development strategy. Production deployments with multiple backend instances should replace it with a Redis-backed fixed-window or sliding-window limiter, and connect the password-reset event to an email provider rather than returning a development token.

RBAC roles and `resource.action` permissions are seeded at startup. Backend endpoints enforce permissions through dependencies; frontend permission helpers only control presentation. Authentication events are written to `audit_logs`.

For local development, set `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` in `.env`. The development-only forgot-password response exposes a reset token so the flow can be tested without an email provider. Never set those bootstrap values in production, and set `COOKIE_SECURE=true` when serving over HTTPS.

## Prerequisites

- Node.js 20+
- Python 3.12+
- Docker & Docker Compose (recommended)

## Quick Start

### 1. Environment

```bash
cp .env.example .env
```

### 2. Infrastructure + Backend (Docker)

```bash
docker compose up --build -d
```

Backend API: http://localhost:8000  
API docs: http://localhost:8000/docs  
Health check: http://localhost:8000/api/v1/health

### 3. Frontend

```bash
npm install
npm run dev
```

Frontend: http://localhost:3000

### Frontend-only development with mock API

The frontend can run without Docker, PostgreSQL, Redis, or the Python backend. Set
`NEXT_PUBLIC_USE_MOCK_API=true` in `.env.local` (or `.env`) and start Next.js:

```bash
npm install
npm run dev
```

Mock mode provides the current authentication and platform health responses. The
mock user is `admin@hospital.org`; any password accepted by the form is sufficient.
When the backend is ready, set `NEXT_PUBLIC_USE_MOCK_API=false` and configure
`NEXT_PUBLIC_API_URL` to use the real API.

## Development Commands

### Frontend

```bash
npm run dev          # Start Next.js dev server
npm run build        # Production build
npm run lint         # ESLint
npm run format       # Prettier
npm run typecheck    # TypeScript strict check
```

### Backend (local, without Docker)

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Ensure PostgreSQL and Redis are running (via Docker Compose or locally) and `DATABASE_URL` / `REDIS_URL` in `.env` are correct.

To create clearly labeled development analytics data, run this once from `backend`:

```bash
python -m scripts.seed_development
```

The script is idempotent and creates `Central Medical Center [DEV SEED]` with code
`DEV-CMC`. The dashboard labels responses that include this development dataset.

Dashboard analytics endpoints are available at `/api/v1/dashboard/summary`,
`/trends`, `/departments`, `/occupancy`, `/revenue`, `/appointment-status`, and
`/insights`. They accept `start_date`, `end_date`, and optional `department_id` query
parameters and aggregate directly from PostgreSQL.

### Docker

```bash
docker compose up --build        # All services
docker compose up postgres redis -d   # Infrastructure only
docker compose logs -f backend   # Tail backend logs
docker compose down              # Stop services
```

## API Conventions

All responses follow a consistent envelope:

**Success**
```json
{
  "success": true,
  "data": {},
  "message": "optional",
  "meta": { "request_id": "...", "timestamp": "..." }
}
```

**Error**
```json
{
  "success": false,
  "error": { "code": "ERROR_CODE", "message": "...", "details": null },
  "meta": { "request_id": "...", "timestamp": "..." }
}
```

## Environment Variables

See [`.env.example`](.env.example) for the full list. Key variables:

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend URL for frontend |
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `CORS_ORIGINS` | Allowed frontend origins |
| `LLM_API_KEY` | LLM provider key (future AI phase) |
| `SESSION_TTL_MINUTES` | Server-side session lifetime |
| `COOKIE_SECURE` | Require HTTPS for auth cookies |
| `BOOTSTRAP_ADMIN_EMAIL` / `BOOTSTRAP_ADMIN_PASSWORD` | Development-only initial administrator |

## Next Recommended Phase

1. **Alembic migrations** — replace `create_all` with versioned auth/RBAC and pgvector migrations
3. **Core CRUD APIs** — patients, admissions, appointments with repository pattern
4. **Ask Hospital AI** — RAG pipeline, tool calling, report generation via Celery
5. **Dashboard UI** — TanStack Table views, Recharts analytics, role-based navigation

## License

Private — Hospital AI Platform
=======
# hospital-ai-dashboard
>>>>>>> ccc2eadf220f18734e42dc070eb01bfc63947d67
