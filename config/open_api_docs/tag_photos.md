
The core resource — a photo asset with its metadata.

Each photo tracks its original resolution, dominant color, alt text, and the photographer who created it. Resolution-specific variants (original, large, medium, small, etc.) are nested under the photo as [Photo Variants](#tag/photo-variants).

### Access control

| Action | Minimum role |
|--------|-------------|
| List, Retrieve | Any authenticated user |
| Create, Update, Delete | `EDITOR` |

### Filtering

| Parameter | Type | Description |
|-----------|------|-------------|
| `photographer_id` | integer | Filter by photographer's database ID |
| `photographer_name` | string | Case-insensitive partial match on photographer name |
| `external_id` | integer | Exact match on the photo's external source ID |
| `min_width` / `max_width` | integer | Filter by original pixel width range |
| `min_height` / `max_height` | integer | Filter by original pixel height range |

### Full-text search

`?search=<query>` searches across `alt` text and photographer name.

### Ordering

`?ordering=<field>` (prefix with `-` for descending). Supported fields: `original_width`, `original_height`, `created_at`, `updated_at`, `external_id`.