# OrgBrain — Execution Intelligence Platform

OrgBrain is an AI-assisted organizational execution intelligence platform. It combines an organizational graph, deterministic delivery simulation, risk detection, workload analysis, and evidence-grounded decision support in a Next.js dashboard.

> Interview note: this repository contains the application source and local development setup. Production readiness, deployment, external LLM integrations, and end-to-end behaviour should be evaluated in the target environment; the documentation distinguishes implemented capabilities from planned work.

## Core capabilities

- **Organizational graph:** models employees, teams, projects, tasks, and task dependencies; uses NetworkX for graph analysis.
- **Execution simulation:** critical-path analysis, delay propagation, capacity checks, and seeded Monte Carlo simulation.
- **Risk intelligence:** identifies execution drift, bottlenecks, concentrated dependencies, and workload/capacity risks.
- **Decision support:** evaluates what-if scenarios and resource-allocation recommendations.
- **Explainability:** uses precomputed application evidence as input to optional Gemini/Groq explanations, with a deterministic fallback when no LLM key is configured.
- **Dynamic updates:** supports task progress/bulk updates, reassignment, employee capacity, project timeline changes, and refreshed organization snapshots.
- **Multi-tenant API:** FastAPI endpoints with JWT authentication and tenant-scoped data access.

## Architecture

```mermaid
flowchart LR
    U[User] --> FE[Next.js 14 / React / TypeScript]
    FE --> API[FastAPI REST API]
    API --> AUTH[JWT Auth + Tenant Context]
    API --> SVC[Application Services]
    SVC --> GRAPH[NetworkX Graph Engine]
    SVC --> SIM[Simulation + Prediction]
    SVC --> RISK[Risk + Workload Analysis]
    SVC --> DEC[Decision + Explainability]
    SVC --> DB[(PostgreSQL)]
    SVC -. optional .-> LLM[Gemini / Groq]
    API -. configured .-> REDIS[(Redis)]
```

## Repository structure

```text
.
├── backend/
│   ├── alembic/                 # Database migrations
│   ├── app/
│   │   ├── api/v1/              # Versioned REST routes
│   │   ├── core/                # JWT security and tenant context
│   │   ├── models/              # SQLAlchemy entities
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/            # Graph, simulation, risk, decision, AI logic
│   │   └── synthetic/           # Deterministic demo data generation
│   ├── tests/                   # Backend tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/app/                 # Next.js routes and layouts
│   ├── src/components/          # Reusable dashboard components
│   ├── src/lib/                 # Typed API client and auth context
│   ├── Dockerfile
│   └── package.json
├── docs/                        # Dynamic update implementation and usage docs
├── docker-compose.yml
└── README.md
```

## Local setup (Docker Compose)

Prerequisites: Docker Desktop / Docker Engine with the Compose plugin.

1. Create a local backend environment file:

   ```bash
   cp backend/.env.example backend/.env
   ```

2. Create a root `.env` file for Docker Compose interpolation and set a strong local demo password. This is required for synthetic seeding:

   ```dotenv
   DEMO_ADMIN_EMAIL=admin@havn.local
   DEMO_ADMIN_PASSWORD=use-a-long-unique-local-password
   ```

   Also set a unique `JWT_SECRET` in `backend/.env` before starting the stack.

3. Start the stack:

   ```bash
   docker compose up --build
   ```

4. Open the frontend at `http://localhost:3000`. The API and interactive OpenAPI docs are at `http://localhost:8000` and `http://localhost:8000/docs`.

Use the `DEMO_ADMIN_EMAIL` and `DEMO_ADMIN_PASSWORD` values you configured to sign in. The seed script exits without creating an account if `DEMO_ADMIN_PASSWORD` is missing.

To stop the stack:

```bash
docker compose down
```

To remove the local database volume too (destructive):

```bash
docker compose down -v
```

## Run components without Docker

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Configure DATABASE_URL, JWT_SECRET, and (optionally) DEMO_ADMIN_EMAIL/DEMO_ADMIN_PASSWORD
alembic upgrade head
python -m app.synthetic.seed
uvicorn app.main:app --reload
```

The backend requires PostgreSQL. Redis is included in the Compose setup; the application can run locally with the configured Redis URL when needed.

### Frontend

```bash
cd frontend
npm ci
# Set NEXT_PUBLIC_API_URL if the API is not running at http://localhost:8000
npm run dev
```

## Tests and build checks

Backend tests:

```bash
cd backend
pytest -q
```

Frontend production build:

```bash
cd frontend
npm ci
npm run build
```

These commands are provided as reproducible checks; run them in your environment before relying on the results. Docker Compose starts the database, migrates the schema, seeds demo data, and launches both services.

## Environment variables

See `backend/.env.example` and `frontend/.env.local.example`. Never commit `.env`, `.env.local`, access tokens, database dumps, or private keys. Use unique secrets per environment and rotate any credentials that may have been shared outside trusted local development.

Important backend settings include:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL connection URL |
| `REDIS_URL` | Redis connection URL |
| `JWT_SECRET` | Secret used to sign access tokens; replace the example value |
| `JWT_ALGORITHM` | JWT signing algorithm |
| `JWT_EXPIRE_MINUTES` | Access-token lifetime |
| `GEMINI_API_KEY` | Optional Gemini explainability provider |
| `GROQ_API_KEY` | Optional Groq fallback provider |
| `DEMO_ADMIN_EMAIL` | Local seeded administrator email |
| `DEMO_ADMIN_PASSWORD` | Required local seeded administrator password |

## API surface

The API is versioned under `/api/v1`; endpoint schemas and interactive examples are available in Swagger UI at `/docs`. Main route groups cover authentication, entities, graph analysis, simulation, risk analysis, decision support, and dynamic updates. The service health endpoint is `/health`.

## Current limitations / areas to discuss

This is an evolving project. Review the implementation and tests before claiming production readiness. Areas documented for further work include rate limiting, audit-log writes, Redis-backed simulation caching, broader CRUD coverage, and additional dedicated team/task/settings views. CORS and secrets must be tightened/configured for the intended deployment environment.

## Interview walkthrough

A useful code walkthrough is:

1. `backend/app/main.py` — FastAPI app and route registration.
2. `backend/app/core/tenancy.py` and `backend/app/core/security.py` — authentication and tenant context.
3. `backend/app/services/graph_service.py` — graph construction and analysis.
4. `backend/app/services/simulation_service.py` — critical path and simulation logic.
5. `backend/app/services/risk_service.py` — risk scoring/detection.
6. `backend/app/services/decision_service.py` — what-if and recommendations.
7. `frontend/src/lib/api.ts` and `frontend/src/lib/auth-context.tsx` — frontend/backend integration.
8. `backend/tests/` — examples of expected behaviour.
