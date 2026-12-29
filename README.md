# CodeSentinel AI

AI-assisted, asynchronous reviews for GitHub pull requests. Built by Mudrika and Shivendra.

**Status: repository preparation only. No application functionality is implemented.**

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

There are no frontend/backend installation or start commands yet; each owner will scaffold their service and commit a dependency lockfile in their first PR. No cloud accounts, paid plans, or AI API keys are required for this preparation stage.

See [architecture](docs/ARCHITECTURE.md), [zero-spend constraints](docs/FREE-TIER.md), and [GitHub setup](docs/GITHUB-SETUP.md).

Follow the [five-phase development roadmap](docs/DEVELOPMENT-PHASES.md) for separate backend/frontend jobs and a cumulative localhost demo after each phase. All phases are planned; none is claimed complete.
