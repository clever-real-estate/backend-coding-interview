
This API uses **JWT (JSON Web Token)** authentication.

### Step 1 — Obtain tokens

`POST /api/v1/auth/token/` with your credentials:

```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "you", "password": "••••••••"}'
```

Returns a short-lived **access token** (default: {{JWT_ACCESS_MINUTES}} min) and a longer-lived **refresh token** (default: {{JWT_REFRESH_DAYS}} day(s)).

### Step 2 — Authorize requests

Pass the access token in every subsequent request:

```
Authorization: Bearer <access_token>
```

### Step 3 — Refresh when expired

```bash
curl -X POST http://localhost:8000/api/v1/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "<refresh_token>"}'
```

> **Security note:** Never store tokens in `localStorage`. Prefer `httpOnly` cookies or short-lived in-memory storage for production deployments.

You can also use Django's built-in session authentication with cookie-based sessions. In that case, ensure you include the CSRF token cookie and header in any non-GET requests:

```http
X-CSRFToken: <csrf_token>
```

<SecurityDefinitions />