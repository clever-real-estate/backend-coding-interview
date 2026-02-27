Manage a catalog of photo assets, their creators, and resolution variants. Photos are sourced from external providers (e.g. Pexels) and can be ingested in bulk via CSV import.

## Key features

- **Full CRUD** for photos, photographers, and photo variants — with rich filtering, search, and ordering on all list endpoints
- **Bulk CSV import** with per-row error tracking: failed rows are logged as `ImportJobError` records; the import job continues processing the remaining rows
- **RBAC** — all authenticated users can read; the `EDITOR` role is required for writes
- **Consistent error envelope** — every error response, regardless of type, follows the same structure:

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

---

Built with passion by **[Branden Williams](https://www.linkedin.com/in/branden-cody-williams/)** as a Backend Engineering Challenge · [✉️ Contact Me](mailto:bcwilliams97+clever-realestate-backend-coding-interview@gmail.com)