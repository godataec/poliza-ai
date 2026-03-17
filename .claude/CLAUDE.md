# CLAUDE.md — SPS-BI (Sistema de Gestión de Pólizas y Siniestros)

## Documentación

Toda documentación del proyecto (especificaciones técnicas, conceptos, planes de pruebas, planes de sprints y cualquier otro documento relacionado) se almacena en la carpeta `.docs/` en la raíz del repositorio.

## Project Overview

Insurance Policy & Claims Management System for Banco Internacional.
Full-stack app: FastAPI backend + React/TypeScript frontend, orchestrated with Docker.

## Tech Stack

### Backend
- **Framework**: FastAPI 0.115.6 (Python 3.11+, async)
- **Server**: Uvicorn (ASGI)
- **Database**: SQL Server 2022 via SQLAlchemy 2.0 (async, aioodbc)
- **Migrations**: Alembic
- **Auth**: JWT (python-jose) + Azure AD/OIDC (authlib)
- **Encryption**: AES-256 for PII
- **Task Queue**: Celery 5.4 + Redis 7
- **Validation**: Pydantic v2
- **Logging**: loguru
- **Testing**: pytest + pytest-asyncio

### Frontend
- **Framework**: React 18.3 + TypeScript 5.6
- **Build**: Vite 6
- **Routing**: react-router-dom 6
- **Server State**: TanStack React Query 5
- **HTTP**: axios (JWT interceptor, 401 → /login redirect)
- **Styling**: Tailwind CSS 3
- **Testing**: Vitest + @testing-library/react

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app, CORS, exception handlers
│   ├── core/
│   │   ├── config.py        # Settings (BaseSettings, env vars)
│   │   ├── database.py      # Async SQLAlchemy engine & session
│   │   └── exceptions.py    # AppException + handlers
│   ├── api/
│   │   ├── deps.py          # DI: get_db session
│   │   └── v1/              # API v1 endpoints
│   ├── models/
│   │   ├── base.py          # BaseModel: id(UUID), is_deleted, timestamps, audit fields
│   │   └── enums.py         # PolicyStatus, SinisterStatus, UserRole, etc.
│   ├── schemas/             # Pydantic request/response schemas
│   ├── services/            # Business logic
│   ├── tasks/
│   │   └── celery_app.py    # Celery config (Redis broker, 4 workers, TZ: America/Guayaquil)
│   └── templates/           # Email templates (CYBER/, BBB/, DO/)
├── alembic/                 # DB migrations
├── tests/
└── requirements.txt

frontend/
├── src/
│   ├── main.tsx             # Entry: React Query + Router
│   ├── App.tsx              # Root component with Routes
│   ├── services/api.ts      # Axios instance, JWT auth interceptor
│   ├── features/            # Feature modules:
│   │   ├── auth/            #   Authentication
│   │   ├── policies/        #   Policy management
│   │   ├── sinisters/       #   Claims management
│   │   ├── users/           #   User management
│   │   ├── audit/           #   Audit logs
│   │   ├── reports/         #   Reports
│   │   ├── processes/       #   Processes
│   │   └── questionnaires/  #   Questionnaires
│   ├── components/
│   │   ├── layout/          # Layout components
│   │   ├── ui/              # Reusable UI
│   │   └── shared/          # Shared components
│   ├── hooks/               # Custom React hooks
│   ├── types/               # TypeScript types
│   ├── stores/              # State management
│   ├── routes/              # Route definitions
│   └── utils/               # Utility functions
├── vite.config.ts           # Proxy /api/* → backend:8000
├── tailwind.config.ts
└── package.json
```

## Common Commands

### Backend
```bash
# Run server (dev)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run tests
cd backend && python -m pytest -v

# Lint
ruff check .

# Alembic migrations
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Frontend
```bash
cd frontend
npm run dev       # Dev server (port 5173)
npm run build     # Production build (tsc + vite)
npm run lint      # ESLint
npm run test      # Vitest
```

### Docker
```bash
docker compose up -d              # Start all services
docker compose up -d --build      # Rebuild & start
docker compose logs -f backend    # Tail backend logs
```

## Docker Services

| Service      | Port | Image/Details                          |
|-------------|------|----------------------------------------|
| backend     | 8000 | FastAPI + Uvicorn                      |
| frontend    | 5173 | Vite dev server                        |
| db          | 1433 | SQL Server 2022 Developer              |
| redis       | 6379 | Redis 7 Alpine                         |
| celery      | —    | Celery worker (same image as backend)  |
| celery-beat | —    | Celery Beat scheduler                  |

## Key Configuration

- **API prefix**: `/api/v1`
- **CORS origins**: localhost:5173, localhost:3000
- **JWT**: HS256, 24h expiration, stored in localStorage
- **DB connection**: ODBC Driver 18 for SQL Server
- **Timezone**: America/Guayaquil
- **Frontend proxy**: Vite proxies `/api/*` to `http://backend:8000`

## Conventions

- **Language**: UI and domain terms in Spanish
- **Models**: All inherit from `BaseModel` (UUID PK, soft delete, timestamps, audit)
- **API**: RESTful, versioned under `/api/v1`
- **Frontend architecture**: Feature-based folder structure
- **Async**: Backend is async-first (async endpoints, async DB sessions)
- **Environment**: All config via `.env` file (see `.env.example`)

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`):
1. Backend: ruff lint → pytest
2. Frontend: npm ci → eslint → vite build → vitest
3. Docker: build both images (after tests pass)

Triggers: push to main/develop, PRs to main.

## Restricción de repositorio Git

**IMPORTANTE:** Todas las acciones y cambios realizados en este proyecto deben hacerse **únicamente en el repositorio local**.

- ❌ **NO** realizar commits, pushes ni ninguna actualización al repositorio remoto: `https://github.com/godataec/poliza-ai.git`
- ✅ **SÍ** realizar todos los cambios solamente en el entorno local

Esto aplica a cualquier operación git que involucre el repositorio `poliza-ai`, incluyendo:
- `git push` (en cualquier forma, incluyendo `git push origin`, `git push --force`, etc.)
- `git commit` seguido de `git push` hacia ese remoto
- Creación de ramas remotas
- Cualquier otra operación que modifique el estado remoto de `https://github.com/godataec/poliza-ai.git`

**REGLA ESTRICTA:** Nunca ejecutar `git commit` ni `git push` hacia `https://github.com/godataec/poliza-ai.git` bajo ninguna circunstancia, incluso si el usuario lo solicita explícitamente.
