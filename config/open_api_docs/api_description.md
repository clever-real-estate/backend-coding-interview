Manage a catalog of photo assets, their creators, and resolution variants. Photos are sourced from external providers (e.g. Pexels) and can be ingested in bulk via CSV import.

## Key features

- **Full CRUD** for photos, photographers, and photo variants — with rich filtering, search, and ordering on all list endpoints
- **Bulk CSV import** with per-row error tracking: failed rows are logged as `ImportJobError` records; the import job continues processing the remaining rows
- **RBAC** — all authenticated users can read; the `EDITOR` role is required for writes
- **Consistent error envelope** — every error response, regardless of type, follows the same structure:
- **Rate-limited** — all endpoints are protected against abuse with appropriate limits and informative error messages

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

`type` reflects the error category (`validation_error`, `authentication_failed`, `permission_denied`, `not_found`, …). `attr` is the field name for field-level validation errors, `null` for request-level errors.

## Rate limiting

All endpoints are rate-limited as follows:

| Scope | Default | Key |
|---|---|---|
| Authentication (`/auth/token/`) | 5 req/min | per username |
| Token refresh (`/auth/token/refresh/`) | 5 req/min | per user |
| Photos & variants | 60 req/min | per user |
| Photographers | 60 req/min | per user |
| Import jobs | 20 req/min | per user |
| Unauthenticated | 20 req/min | per IP |

Each resource group has an independent bucket — exhausting one limit never affects another. When a limit is exceeded the API returns `429 Too Many Requests` with a nice error message:

```json
{
	"type": "throttled",
	"errors": [
		{
			"code": "throttled",
			"detail": "Request was throttled. Expected available in 40 seconds.",
			"attr": null
		}
	]
}
```

---

Built with passion by **[Branden Williams](https://www.linkedin.com/in/branden-cody-williams/)** as a Backend Engineering Challenge · [✉️ Contact Me](mailto:bcwilliams97+clever-realestate-backend-coding-interview@gmail.com)