# CodeSentinel AI

AI-assisted, asynchronous reviews for GitHub pull requests. Built by Mudrika and Shivendra.

**Status: the Phase 1 backend and merged frontend run together locally, with browser connectivity verified. The UI still uses its own synthetic fixtures; backend data integration and shared API review remain pending.**

## Planned workspace

| Path | Responsibility |
| --- | --- |
| `frontend/` | React + TypeScript dashboard |
| `backend/` | FastAPI API and Celery worker, sharing Python models and services |
| `docs/` | Architecture, API agreement, collaboration and deployment decisions |
| `compose.yaml` | Local PostgreSQL and Redis only |

## Start here

1. Read [collaboration](docs/COLLABORATION.md). Mudrika owns the backend; Shivendra owns the frontend.
2. Install Git, a supported Node.js LTS, Python 3.13, and Docker Desktop (or a compatible Compose engine).
3. Copy `.env.example` to `.env`. These defaults are for local development only.
4. Run `docker compose config --quiet`, then `docker compose up -d`.
5. Build functionality in separate branches after agreeing on [the API contract](docs/API-CONTRACT.md).

For the runnable local backend, follow [backend setup](backend/README.md), and for the merged dashboard follow [frontend setup](frontend/README.md). Start both services to inspect the connected local preview. Docker and cloud accounts are not required; the Compose steps above prepare later infrastructure. No paid services or AI API keys are required.

See [architecture](docs/ARCHITECTURE.md), [zero-spend constraints](docs/FREE-TIER.md), and [GitHub setup](docs/GITHUB-SETUP.md).

Follow the [five-phase development roadmap](docs/DEVELOPMENT-PHASES.md) for separate backend/frontend jobs and a cumulative localhost demo after each phase. See the [Phase 1 backend report](docs/phase-reports/phase-1-backend.md) for this local increment and pending integration work.

Phase 2 backend work is now available locally: see [setup](docs/PHASE-2-SETUP.md) and [delivery status](docs/phase-reports/phase-2-backend.md). Live sign-in requires a configured PostgreSQL database and GitHub App; neither has been configured or verified yet. The existing Phase 1 demo remains available.
