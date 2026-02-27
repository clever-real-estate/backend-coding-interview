# Photo Management API

A REST API for managing photos, photographers, and image variants, with bulk CSV ingestion, role-based access control, and per-resource rate limiting. Built with Django 6, DRF, PostgreSQL, and Redis.

## Quick Start (Docker)

```bash
cp .env.example .env
docker compose up
```

Starts PostgreSQL 17, Redis 7, and Gunicorn. Runs migrations automatically and creates three development users:

| Username | Password | Role |
| --- | --- | --- |
| `admin` | `admin` | superuser + EDITOR |
| `editor` | `editor` | EDITOR (read + write) |
| `reader` | `reader` | authenticated (read-only) |

API at `http://localhost:8000/api/v1/` · Docs at `http://localhost:8000/api/docs/`

## Manual Setup

Requires Python 3.14, PostgreSQL, Redis, and [`uv`](https://docs.astral.sh/uv/).

```bash
cp .env.example .env
uv sync --group dev
uv run python manage.py migrate
uv run python manage.py create_default_users
uv run python manage.py runserver
```

To seed the database from the provided `photos.csv`:

```bash
uv run python manage.py seed
```

Or use the `POST /api/v1/import-jobs/` endpoint to upload a CSV directly.

## Running Tests

Tests use SQLite and in-memory caching — no external services needed:

```bash
# After setting up the virtual environment and installing dependencies as above
source .venv/bin/activate

# Run linters, formatters, and test suite
pre-commit run --all-files

# Run tests without coverage
uv run pytest apps/ config/ -q

# Run tests with coverage report
uv run pytest apps/ config/ --cov=apps --cov=config --cov-report=term-missing
```

## API Documentation

Modern API docs are available at `/api/docs/` (Redoc) once the server is running. The raw OpenAPI schema is at `/api/schema/` and committed to [`schema/v1.yaml`](schema/v1.yaml).

The schema is regenerated, validated, and linted via pre-commit hooks on every commit, so there's no drift between the docs and the implementation.

## Architecture Decisions

### Data model

Five models: `Photographer`, `Photo`, `PhotoVariant`, `ImportJob`, `ImportJobError`.

![Data Model Diagram](docs/DB_Models.png)

The FK constraint choices are deliberate. `Photographer` uses `PROTECT` — editorial metadata shouldn't silently vanish if something tries to delete a photographer that photos still reference. `PhotoVariant` cascades on photo deletion because a variant with no parent is meaningless. `Photo` holds a nullable `SET_NULL` reference to its `ImportJob`, so that photos outlive their import context — old job records can be purged without cascading into production data.

`ImportJob` and `ImportJobError` together make bulk imports observable: every failed row gets its own error record with the row number, external ID, and what went wrong. The job continues processing after a row error rather than aborting, so a partially-bad CSV still produces useful data. The job status (`complete` vs. `failed`) reflects whether the import was clean, not whether it ran at all.

### Error responses

Every error — validation failures, auth errors, 404s, 429s, 500s — uses the same envelope:

```json
{
  "type": "validation_error",
  "errors": [
    {
      "code": "required",
      "detail": "This field is required.",
      "attr": "external_id"
    }
  ]
}
```

Implemented in a single exception handler (`config/exceptions.py`) registered globally. Clients only need one error-parsing path.

### Rate limiting

Each resource group has its own independent throttle scope backed by Redis. Exhausting the photos limit doesn't affect photographers, and so on. The token endpoint is keyed on the submitted username rather than IP, which bounds per-account brute force regardless of how many source IPs an attacker controls.

### RBAC

Two roles: any authenticated user can read; the `EDITOR` group is required for writes. Import endpoints are editor-only on both reads and writes. Implemented with Django's built-in Groups and a custom DRF permission class — simple, transparent, and enough for a two-role system.

### Pagination

Page-number based (default 20, max 1000). The tradeoff is that `OFFSET` queries degrade and `COUNT(*)` runs on every list request as the dataset grows. Cursor-based pagination eliminates both but makes arbitrary page jumps impossible, which is a real UX cost worth accepting deliberately rather than by default. At the scale of CSV-ingested photos this isn't a problem; for a catalog growing into the millions it would be the first thing I'd change.

## What I'd Add With More Time

**Async import processing.** Right now `POST /import-jobs/` blocks while the entire CSV is processed synchronously. The right approach is to accept the upload, enqueue a Celery task (Redis is already in the stack), and return `202 Accepted` with the job ID to poll. The data model already supports this — `ImportJob` has a status field and the polling endpoint exists — it's purely a matter of moving the work off the request thread.

**Structured logging.** There's no `LOGGING` configuration. In production I'd add JSON logs with request IDs and import job correlation before putting this in front of real traffic.

**Full-text search.** Current search is `icontains`, which table-scans without an index. PostgreSQL's `pg_trgm` extension enables fast trigram-based fuzzy search without a separate service.

**HTTPS configuration.** `prod.py` has HTTPS/HSTS settings stubbed and commented because the right config depends on the deployment topology — whether TLS terminates at the app or at a load balancer changes which settings to enable.

**Error reporting.** `config/exceptions.py` is the right place to add Sentry or Grafana — one call captures every unhandled error.

## Assumptions

- `external_id` values from the CSV are stable identifiers from the upstream provider. Photos and photographers are deduplicated by them. Re-importing the same row logs an error rather than silently overwriting.
- EDITOR users are provisioned manually. There's no self-service signup or role promotion — `create_default_users` is for local development and evaluation only.
- Redis is a hard runtime dependency. Rate limiting falls back to `LocMemCache` in the test environment but there's no production fallback.


That's all for now! Thanks for taking the time to review this.

Best,
- Branden Williams