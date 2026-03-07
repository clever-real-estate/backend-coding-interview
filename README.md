# PhotoManager API

A small, API-only Rails service for managing photo metadata with token-based authentication.

**Local Setup**
1. Install Ruby `3.3.6` and PostgreSQL.
2. Install gems: `bundle install`.
3. Create and migrate the database (also loads seed data from `db/photos.csv`): `bin/rails db:setup`.
4. Start the server: `bin/rails server`.

Run tests with `bin/rails test`. If you need to reload CSV data later, use `bin/rails db:seed`.

**Design**
- API-only Rails app backed by PostgreSQL.
- Authentication is session-based with bearer tokens. Users register or sign in to receive a `raw_token`, which is sent in the `Authorization: Bearer <token>` header. Only hashed token digests are stored.
- Data model is normalized: `photos` belong to `photographers` and have many `photo_sources` (one URL per size). `external_id` is unique for photos and photographers, and each photo enforces unique source sizes.
- Query and response objects separate concerns: `Api::V1::PhotosQuery` handles pagination/scoping, and `Api::V1::PhotosQueryResponse` shapes the payload. `index` returns base photo attributes plus pagination, while `show` includes photographer and source URLs.
- The source dataset lives at `db/photos.csv`, and the schema maps directly to its fields.

**Assumptions**
- The API is a metadata service; it stores photo metadata and source URLs, not image binaries.
- A photo is uniquely identified by the dataset `external_id`, which is treated as stable and globally unique.
- Photographers are distinct entities with their own external identity and profile URL, and a photo always belongs to exactly one photographer.
- Source URLs are immutable per photo-size; each size is stored once per photo and the sizes in the examples are an exhaustive enumeration of options.
- Authentication is required for all API endpoints; access is scoped to authenticated users but not further restricted by ownership (single-tenant for now).
- Pagination defaults are designed for API consumers (sensible `per_page` defaults with a hard max).

**Next Steps**
- Add index filters (photographer and other criteria).
- Add create action to enter new details.
- Add update action to alter details.
- Add `PhotosDatasetController` to upload a new CSV dataset.
- Add admin user type with Pundit authorization.
- Add response caching for photo index/show once query patterns stabilize.
- Use session `last_used_at` tracking with forced expiration (idle timeout) for active sessions.

**API Examples**
Assumes the server is running on `http://localhost:3000`.

Create an account:
```bash
curl -s -X POST http://localhost:3000/registrations \
  -H "Content-Type: application/json" \
  -d '{
    "user": {
      "name": "Jane Doe",
      "email": "jane@example.com",
      "password": "password123",
      "password_confirmation": "password123"
    }
  }'
```

Log in:
```bash
curl -s -X POST http://localhost:3000/session \
  -H "Content-Type: application/json" \
  -d '{
    "session": {
      "email": "jane@example.com",
      "password": "password123"
    }
  }'
```

Use the returned `raw_token` in the `Authorization` header:
```bash
export PHOTO_API_TOKEN="paste-raw-token-here"
```

Fetch your account:
```bash
curl -s http://localhost:3000/account \
  -H "Authorization: Bearer $PHOTO_API_TOKEN"
```

Update your account:
```bash
curl -s -X PATCH http://localhost:3000/account \
  -H "Authorization: Bearer $PHOTO_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user": {
      "name": "Jane Updated"
    }
  }'
```

List photos (paginated):
```bash
curl -s "http://localhost:3000/api/v1/photos?page=1&per_page=25" \
  -H "Authorization: Bearer $PHOTO_API_TOKEN"
```

Fetch a single photo by id (includes photographer and sources):
```bash
curl -s http://localhost:3000/api/v1/photos/1 \
  -H "Authorization: Bearer $PHOTO_API_TOKEN"
```
