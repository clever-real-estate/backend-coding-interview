# Clever Backend Engineering Challenge Summary

**Candidate: Makoto Sadahiro (sadahiro@gmail.com)**

## Disclosures

- **Tools used**: As the instructions state "Use whatever tools and libraries you believe are appropriate" — I used IDE, web search, and AI tools to help me complete this assignment.

## Assumptions

In the real world, I would clarify the assumptions with the stakeholders before making design decisions. For the purpose of this take-home assignment, I made the following assumptions based on my understanding of the requirements and common practices in similar projects.

- **Data**: I assume that the `photos.csv` file is well-formed and contains valid data for all required fields. I assume that the API will be used in a controlled environment where the number of photos and users is manageable without needing advanced scaling or optimization techniques.
- **Duplicate handling**: I assume each photo `id` and `photographer_id` are unique and consistent across the lifetime of the project. If there are duplicates, the import script will update the existing records instead of creating new ones.

## Design Decisions

- **API design**: I chose to return the set of all photo URLs rather than a single URL by an enumerated size parameter. This is because the amount of data is limited and it allows user-side flexibility while keeping the API simple. If the data size were larger or had many more size options (or even other fields), I would consider a column-based API design where the user can specify the photo size or fields they want to retrieve. API key authentication is used via the `x-api-key` header. Authorized users are maintained in the `users` table where the hashed API key is stored. User creation/registration is not implemented and is assumed to be handled separately.
- **Database**: I chose PostgreSQL for the database container due to its simple and well-understood behavior for this use case. Row-based operations are appropriate since we are retrieving the entire row for queries. If the data size were larger or if we had more size options or fields to retrieve, I would consider a column-based database to avoid retrieving the entire row. Similarly, if we had no search requirements and only needed to retrieve entire records, a document-based database would be a good option.
- **Framework**: I chose FastAPI for the API container because of its simplicity and good query parameter validation.
- **Data model**: I chose raw SQL queries for database interaction instead of using an ORM to keep things simple and straightforward.
- **Logging**: I omitted logging for simplicity, but in a real-world application I would consider a logging middleware/framework to track API requests, database interactions, and any errors that occur.

## Seeding Users

One test user is automatically seeded into the database when the API container starts up, using the `.env` file for configuration.

## Etc.

- `.env` file with sensitive information should not be committed to a repository in a production setup. For the purpose of this take-home assignment, I have included the `.env` file for ease of setup.

## Overview

A RESTful API for querying Pexels photo data, backed by PostgreSQL. Photo data is loaded from a CSV via a manual import script. All endpoints require API key authentication.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐
│       api       │────▶│       db        │
│   (port 8000)   │     │   (port 5432)   │
│   FastAPI /     │     │  PostgreSQL 16  │
│   Python 3.11   │     │                 │
└─────────────────┘     └─────────────────┘
```

### Containers

| Container | Purpose | Port |
|-----------|---------|------|
| api | FastAPI application | 8000 |
| db | PostgreSQL 16 | 5432 |

## Getting Started

1. Clone the repository.

2. Review environment variables:
   ```bash
   cat .env
   # .env is pre-filled for reviewer convenience.
   # Edit values if needed before starting.
   ```

3. Start all containers:
   ```bash
   docker compose up --build
   ```

4. Import photo data (one-time, safe to re-run):
   ```bash
   docker compose exec api python scripts/import_photos.py
   ```

5. Query the API:
   ```bash
   curl -H "x-api-key: clever_apikey" http://localhost:8000/photos
   ```

6. Explore the interactive API docs (Swagger UI):
   ```
   http://localhost:8000/docs
   ```

## API Endpoints

All endpoints require the `x-api-key` header.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/photos` | GET | List / filter photos |
| `/photos/{id}` | GET | Get a single photo by ID (404 if not found) |
| `/photos/search` | GET | Partial-text search |

### `GET /photos`

Returns a list of photos. All parameters are optional.

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | integer | Exact photo ID |
| `photographer` | string | Exact photographer name (case-insensitive) |
| `photographer_id` | integer | Exact photographer ID |
| `after_created_at` | datetime | Records created after this timestamp (ISO-8601) |
| `before_created_at` | datetime | Records created before this timestamp (ISO-8601) |
| `after_updated_at` | datetime | Records updated after this timestamp (ISO-8601) |
| `before_updated_at` | datetime | Records updated before this timestamp (ISO-8601) |
| `limit` | integer | Page size, 1–1000 (default: 100) |
| `offset` | integer | Page offset (default: 0) |
| `sort_by` | string | `id` (default), `photographer_id`, `created_at`, `updated_at` |
| `sort_order` | string | `asc` (default), `desc` |

```bash
# All photos
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos"

# Filter by photographer ID
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos?photographer_id=57767809"

# Filter by exact photographer name (case-insensitive)
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos?photographer=Felix"

# Date range filter
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos?after_created_at=2024-01-01T00:00:00Z"

# Pagination
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos?limit=5&offset=10"
```

### `GET /photos/search`

Case-insensitive partial-text search. At least one parameter required. Multiple parameters are combined with AND.

| Parameter | Type | Description |
|-----------|------|-------------|
| `photographer` | string | Partial photographer name |
| `alt` | string | Partial alt text |
| `limit` | integer | Page size, 1–1000 (default: 100) |
| `offset` | integer | Page offset (default: 0) |
| `sort_by` | string | `id` (default), `photographer_id`, `created_at`, `updated_at` |
| `sort_order` | string | `asc` (default), `desc` |

```bash
# Partial alt text search
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos/search?alt=lake"

# Partial photographer search (case-insensitive)
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos/search?photographer=fel"

# Combined (AND)
curl -H "x-api-key: clever_apikey" "http://localhost:8000/photos/search?photographer=felix&alt=lake"
```

## Authentication

All endpoints require an API key passed via the `x-api-key` header.

- API keys are hashed with SHA-256 before storage; the plain-text key is never persisted.
- On each request, the provided key is hashed and compared against the `users` table.
- A `401` is returned for an unrecognized or inactive key; `422` if the header is missing entirely.

## Running the Import Script

The import script reads `photos.csv` and upserts rows into the `photos` table. It is safe to run multiple times — existing records are updated and `created_at` is preserved.

```bash
# Default path (/data/photos.csv inside the container)
docker compose exec api python scripts/import_photos.py

# Custom CSV path
docker compose exec api python scripts/import_photos.py /data/photos.csv
```

## Project Structure

```
.
├── api/
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── requirements-test.txt
│   ├── pytest.ini
│   ├── main.py                  # FastAPI app + lifespan startup
│   ├── database.py              # asyncpg connection pool + JSONB codec
│   ├── auth.py                  # x-api-key validation dependency
│   ├── db_init.py               # Idempotent schema setup + user seed
│   ├── routes/
│   │   └── photos.py            # GET /photos, GET /photos/search
│   ├── scripts/
│   │   └── import_photos.py     # Manual CSV import (upsert)
│   └── tests/
│       ├── conftest.py          # Shared fixtures (base URL, auth headers)
│       ├── unit/
│       │   ├── test_auth.py     # hash_api_key pure-function tests
│       │   └── test_photos.py   # _row_to_photo, Pydantic model tests
│       └── smoke/
│           └── test_smoke.py    # End-to-end tests against live stack
│
├── data/
│   └── photos.csv               # Source photo data (Pexels)
├── docker-compose.yml
└── .env                         # Credentials (committed for reviewer convenience only)
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | PostgreSQL database name |
| `API_KEY` | Plain-text API key for the seed user |
| `SEED_FIRST_NAME` | First name of the auto-seeded user |
| `SEED_LAST_NAME` | Last name of the auto-seeded user |
| `SEED_EMAIL` | Email of the auto-seeded user (unique constraint) |

## Testing

Test dependencies (`pytest`, `requests`) are included in `requirements-test.txt` and installed automatically during `docker compose up --build`. No manual setup needed.

```bash
# All tests (requires running stack)
docker compose exec api pytest -v

# Unit tests only (no running stack needed)
docker compose exec api pytest tests/unit -v

# Smoke tests only
docker compose exec api pytest tests/smoke -v
```

55 tests total: 14 unit, 41 smoke.

## Database Schema

### `users`

| Column | Type | Constraints |
|--------|------|-------------|
| `id` | UUID | Primary key, auto-generated |
| `first_name` | VARCHAR(255) | Not null |
| `last_name` | VARCHAR(255) | Not null |
| `email` | VARCHAR(255) | Unique, not null |
| `api_key_hash` | VARCHAR(64) | Unique, not null |
| `active` | BOOLEAN | Default true |
| `created_at` | TIMESTAMPTZ | Default now() |
| `updated_at` | TIMESTAMPTZ | Auto-updated by trigger |

### `photos`

| Column | Type | Constraints |
|--------|------|-------------|
| `id` | BIGINT | Primary key (from CSV) |
| `width` | INTEGER | Not null |
| `height` | INTEGER | Not null |
| `url` | TEXT | Not null |
| `photographer` | TEXT | Not null |
| `photographer_url` | TEXT | Not null |
| `photographer_id` | BIGINT | Not null, indexed |
| `avg_color` | VARCHAR(7) | Nullable |
| `src` | JSONB | Not null (original, large2x, large, medium, small, portrait, landscape, tiny) |
| `alt` | TEXT | Not null |
| `photographer_normalized` | TEXT | Lowercase; GIN trigram index |
| `alt_normalized` | TEXT | Lowercase; GIN trigram index |
| `created_at` | TIMESTAMPTZ | Default now(), indexed |
| `updated_at` | TIMESTAMPTZ | Auto-updated by trigger, indexed |

## What I Would Add With More Time

- **Rate limiting** — per API key request throttling to prevent abuse.
- **ORM DB access** — when the fields of the photo table grow larger with more complex filtering.
- **Structured logging** — JSON-formatted logs with request ID, user ID, and latency for easier observability, useful for infrastructure such as the ELK stack with monitoring and alerting such as AWS CloudWatch + SNS.
