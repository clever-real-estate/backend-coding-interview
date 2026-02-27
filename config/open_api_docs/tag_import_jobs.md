A photo import job ingests a batch of photos from a CSV file in a single operation.

### How it works

1. `POST /api/v1/import-jobs/` — send the raw CSV as the request body (`Content-Type: text/csv`)
2. Each row is processed atomically; rows that fail validation are saved as [ImportJobError](#tag/import-jobs/operation/list_import_job_errors) records and do **not** abort the job
3. The completed `ImportJob` object is returned, reflecting the final `status`, row counts, and error count

### Job lifecycle

```
pending → processing → complete
                     ↘ failed   (if at least one row error, or invalid CSV structure)
```

### Required CSV columns

`id`, `width`, `height`, `url`, `photographer`, `photographer_url`, `photographer_id`, `avg_color`, `alt`

### Optional variant columns

`src.original`, `src.large2x`, `src.large`, `src.medium`, `src.small`, `src.portrait`, `src.landscape`, `src.tiny`

### Access control

All import job endpoints require the **`EDITOR`** role.

### Inspecting results

After creating a job, use the nested sub-resources to drill into what was imported:

- `GET /api/v1/import-jobs/{id}/photos` — photos created by this job
- `GET /api/v1/import-jobs/{id}/errors` — per-row validation failures, ordered by `csv_row_number`