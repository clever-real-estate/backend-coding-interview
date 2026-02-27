A variant is a differently sized or cropped rendition of a parent [photo](#tag/photos) (for example: `original`, `large2x`, `large`, `medium`, `small`, `tiny`, `portrait`, `landscape`).

Variants are exposed in two ways:

---

**1. Inline with the parent photo (read access)**

When retrieving photos, variants are included directly in the photo representation under the `variants` field.

```http
GET /api/v1/photos/
GET /api/v1/photos/{id}/
```

Example response (truncated):

```json
{
  "id": 123,
  "alt": "Mountain at sunrise",
  "variants": [
    {
      "id": 1,
      "variant_type": "large",
      "width": 1920,
      "height": 1080
    },
    {
      "id": 2,
      "variant_type": "thumbnail",
      "width": 300,
      "height": 200
    }
  ]
}
```

For read operations, this is typically the primary way variants are accessed.

---

**2. Nested under a specific photo (mutations + scoped access)**

```http
GET    /api/v1/photos/{photo_id}/variants/
POST   /api/v1/photos/{photo_id}/variants/
PATCH  /api/v1/photos/{photo_id}/variants/{id}/
DELETE /api/v1/photos/{photo_id}/variants/{id}/
```

This is the endpoint used for creating, updating, or deleting variants, and for working within the context of a specific parent photo.

---

Each `(photo, variant_type)` pair is unique. Attempting to create a duplicate variant type for the same photo returns:

```http
409 Conflict
```

---

### Access control

| Action                 | Minimum role           |
| ---------------------- | ---------------------- |
| List, Retrieve         | Any authenticated user |
| Create, Update, Delete | `EDITOR`               |
