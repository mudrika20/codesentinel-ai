# Backend workspace

Reserved for FastAPI and a Celery worker sharing one Python package. Ownership: to be chosen by Mudrika and Shivendra.

First implementation PR: choose dependency tooling, commit a lockfile, configure lint/tests, and agree on API schemas. Subsequent work covers migrations, OAuth sessions, GitHub App installation access, verified webhooks, persistent jobs, reviews and approved comment publication.

Use local PostgreSQL and Redis from the root Compose file. No API endpoints or worker tasks exist yet.
