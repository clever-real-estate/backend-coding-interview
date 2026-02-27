Represents the creator of a photo. Photographers are created automatically during [CSV import](#tag/import-jobs) and can also be managed manually.

Each photographer maps to their external Pexels profile via `external_id`, enforced as unique to prevent duplicates across import runs.

### Access control

| Action | Minimum role |
|--------|-------------|
| List, Retrieve | Any authenticated user |
| Create, Update, Delete | `EDITOR` |

### Filtering

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Case-insensitive partial match |
| `url` | string | Case-insensitive partial match on `profile_url` |
| `external_id` | integer | Exact match |

### Full-text search

`?search=<query>` searches across `name`, `profile_url`, and `external_id`.