# Clever's Backend Engineering Challenge - Jake E.'s Submission

To interpolate a famous quote, "If I had more time, I would've written less code...".
Given the 2–6 hour constraint, I focused on implementing a clean, well-structured core with clear extension points rather than maximizing feature breadth.

## Overall Architecture

I implemented a RESTful API for the photo management service using a Node.js backend with TypeScript for type safety and maintainability. The API follows a layered architecture:

- Routers – Handles HTTP requests, routes them to controllers.
- Controllers – Implements core application logic and interacts with the database.
- Data Access Layer (Prisma) – Encapsulates persistence and schema enforcement.
- PostgreSQL – Primary relational datastore.

Authentication is implemented using JWTs (via jose) with a symmetric signing secret loaded from environment configuration.

The system is intentionally designed to be:

- Stateless – Enables horizontal scaling behind a load balancer.
- Container-friendly – Database runs in Docker for reproducible environments.
- Layered and testable – HTTP concerns are separated from persistence logic.

### Design Philosophy

Given the time constraint, I prioritized:

- Clear separation of responsibilities.
- Predictable RESTful resource modeling.
- Explicit trade-offs.
- Production-leaning foundation with core pieces in place.

While business logic currently resides in controllers for simplicity, the structure cleanly supports extracting a dedicated service layer without altering route contracts.

### Resource Modeling

Primary resources:

- `User`
- `Photo`

Endpoints follow REST conventions:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/photos`
- `GET /api/photos/:id`
- `POST /api/photos`
- `PUT /api/photos/:id`
- `DELETE /api/photos/:id`

Design decisions:

- Consistent JSON response format.
- Appropriate HTTP status codes (200, 201, 400, 401, 404, 500).
- Clear resource-based routing.
- Authentication enforced at the middleware layer.

Pagination and filtering were not implemented due to time constraints, but the API shape supports adding query-based pagination (`limit`, `cursor`/`offset`) without breaking compatibility.

## Technology Choices

### Node.js

Node.js is well-suited for IO-bound services like this one (database queries, authentication, JSON APIs). Its event loop model enables high concurrency for typical REST workloads.

While CPU-bound workloads would require worker threads or offloading to separate services, this API is primarily IO-driven and aligns well with Node’s strengths.

Operationally, Node integrates well with container-based deployment and horizontal scaling.

### TypeScript

TypeScript provides:

- Compile-time type safety.
- Better IDE support and refactor confidence.
- Strong alignment with Prisma’s generated types.

For a CRUD-heavy API, type safety significantly reduces runtime errors and improves maintainability.

Trade-off: introduces a build step and slightly more upfront verbosity. Given maintainability goals, this was worthwhile.

### Prisma

Prisma was selected because:

- Strong TypeScript integration.
- Declarative schema management.
- Clear migration workflow.
- Reduces boilerplate for CRUD operations.

Trade-offs:

- Less granular control than raw SQL.
- Risk of inefficient queries if not monitored.
- ORM abstraction may obscure query plans.

In a production environment, I would monitor generated SQL and introduce raw queries selectively for performance-critical paths.

### Postgres

PostgreSQL was selected because:

- Strong ACID guarantees.
- Mature indexing and query planner.
- Excellent support across cloud providers.
- Appropriate for structured relational data.

The dataset is structured and relational, making a relational database a natural fit.

## Database Design

### Schema

Two primary tables:

- `User`
- `Photo`

Current implementation does not enforce ownership relationships due to time constraints, but schema design anticipates adding a `user_id` foreign key to `Photo`.

### Indexing

Indexes were added on:

`User.email` (frequent lookup during authentication).

`Photo.photographer` (anticipating filtering use cases).

Indexes introduce additional write overhead but significantly improve read performance for expected query patterns. Given this is a read-heavy domain (photo retrieval), that trade-off is acceptable.

### Data Ingestion

A Node script ingests photos.csv, performs basic transformation, and inserts records.
Excluded columns:

- Derived image sizes.

Assumption: the highest fidelity URL can be transformed downstream (e.g., via CDN or edge processing) rather than storing multiple redundant sizes.

In production, ingestion would include:

- Validation of malformed rows.
- Batch inserts.
- Transactional safety.
- Idempotent re-runs.

## Security

### Authentication

Authentication is implemented using JWTs signed with a symmetric secret.

Design decisions:

- Stateless authentication for horizontal scalability.
- Secret managed via environment configuration.
- Token verification middleware applied to protected routes.

Current limitations (due to time constraints):

- No refresh token flow.
- No token rotation strategy.
- Basic authorization (all authenticated users have equal privileges).

### Password Storage

Passwords are hashed using bcrypt (upgrade path to Argon2 is noted below). Passwords are never stored in plaintext.

### Authorization

Currently:

- All authenticated users can create and view photos
- Only users who created a photo can delete or edit it

Production-ready next step would be:

- Introduce role-based access control if needed.

### Input Validation

Prisma protects against SQL injection when not using raw queries. However, explicit schema validation (e.g., via Zod or Joi) would be added in production to:

- Enforce request shapes.
- Provide clearer error responses.
- Prevent invalid payloads early.

### Error Handling

- Consistent HTTP status codes.
- Structured error responses.
- Try/catch around persistence calls to prevent process crashes.

A production deployment would add:

- Centralized error middleware.
- Structured logging.
- Correlation IDs for request tracing.

### Supply Chain

To harden the application for production, packages must be updated to reduce the vulnerabilities present. In the interest of time, this was not done.

## Testing

Implemented:

- Unit tests with Jest.
- Core logic tested independently from transport layer.

Trade-offs:

- Database interactions mocked.
- No integration or end-to-end tests.

With more time, I would add:

- Integration tests against a test database.
- Authentication flow tests.
- API contract tests based on OpenAPI schema.

## Features Implemented

- CSV ingestion and database persistence.
- User registration and login.
- JWT-based authentication.
- Full CRUD for photos.
- OpenAPI-based documentation.
- Unit test coverage for core logic.
- Dockerized database for reproducibility.

I prioritized building a clean, extensible foundation over implementing advanced features superficially.

## Setup

### Requirements

1. Docker
2. Node v22

### Steps

From project root:

1. `docker compose up -d`
2. `npm install`
3. `npx prisma migrate dev`
4. `npm run dev`
5. Register an admin user (must be done before seeding db)

- POST http://localhost:3000/api/auth/register
- Include email and password in request body.
- Notate your token, it will need to be included in future requests as a bearer token.

6. In another terminal, run `npx tsx ./src/util/scripts/seedDb.ts`
7. Using Postman, curl, or any other API testing tool, execute requests using the token provided as a bearer token.

### Running Tests

1. After following the above setup instructions, run `npm run test` to execute tests once, or `npm run test:watch` to execute tests in watch mode.

## Future Improvements

If this were to move toward production, I would prioritize:

### API Improvements

- Cursor-based pagination.
- Filtering by photographer and description.
- Request schema validation (Zod).

### Security

- Refresh token flow.
- Token expiration enforcement.
- Rate limiting.
- Brute-force protection.
- Argon2 password hashing.
- CORS hardening.
- Resolve dependency vulnerabilities.

### Observability

- Structured logging (JSON logs).
- Request IDs.
- Metrics (latency, error rate, throughput).
- Health check endpoints.
- Centralized log aggregation.

### Performance

- Connection pooling tuning.
- Query performance analysis.
- Optional Redis caching for frequently accessed photos.
- Load testing.

### Deployment

- Containerized application image.
- ECS/Fargate or equivalent orchestration.
- Managed Postgres (RDS).
- Automated migrations.
- Infrastructure as Code (Terraform).
- Blue/green or rolling deployments.

## Assumptions

- Dataset is trusted and not adversarial.
- All users can view all photos.
- Expected workload is moderate (read-heavy).
- Photo storage itself is external; this API stores metadata only.
- Horizontal scaling is preferred over vertical scaling.

## API Documentation

To view the documentation, navigate to http://localhost:3000/api-docs after running the above setup instructions.

## Summary

This implementation delivers a clean, testable, and extensible RESTful API that meets the baseline requirements while laying groundwork for production hardening.

Given the time constraint, I prioritized:

- Clear architecture
- Correctness
- Extensibility
- Security fundamentals
- Explicit trade-offs

With additional time, the next focus areas would be authorization enforcement, pagination, observability, and production deployment automation.
