#!/usr/bin/env python3
"""
Populate (or refresh) the photos table from photos.csv.

Run manually from inside the api container:
    python scripts/import_photos.py
    python scripts/import_photos.py /custom/path/to/photos.csv

Behaviour:
  - New rows are inserted.
  - Existing rows (matched by id) are updated with the latest CSV values
    while preserving created_at.
"""

import asyncio
import csv
import json
import os
import sys
from pathlib import Path

import asyncpg

DEFAULT_CSV = Path(os.environ.get("PHOTOS_CSV_PATH", "/data/photos.csv"))


async def import_photos(csv_path: Path = DEFAULT_CSV) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found at {csv_path}")

    conn = await asyncpg.connect(
        host=os.environ.get("DB_HOST", "db"),
        port=int(os.environ.get("DB_PORT", "5432")),
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        database=os.environ.get("POSTGRES_DB", "clever_db"),
    )

    inserted = updated = errors = 0

    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                src = {
                    "original":  row["src.original"],
                    "large2x":   row["src.large2x"],
                    "large":     row["src.large"],
                    "medium":    row["src.medium"],
                    "small":     row["src.small"],
                    "portrait":  row["src.portrait"],
                    "landscape": row["src.landscape"],
                    "tiny":      row["src.tiny"],
                }
                try:
                    result = await conn.execute(
                        """
                        INSERT INTO photos (
                            id, width, height, url,
                            photographer, photographer_url, photographer_id,
                            avg_color, src, alt,
                            photographer_normalized, alt_normalized
                        ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12)
                        ON CONFLICT (id) DO UPDATE SET
                            width                   = EXCLUDED.width,
                            height                  = EXCLUDED.height,
                            url                     = EXCLUDED.url,
                            photographer            = EXCLUDED.photographer,
                            photographer_url        = EXCLUDED.photographer_url,
                            photographer_id         = EXCLUDED.photographer_id,
                            avg_color               = EXCLUDED.avg_color,
                            src                     = EXCLUDED.src,
                            alt                     = EXCLUDED.alt,
                            photographer_normalized = EXCLUDED.photographer_normalized,
                            alt_normalized          = EXCLUDED.alt_normalized,
                            updated_at              = NOW()
                        """,
                        int(row["id"]),
                        int(row["width"]),
                        int(row["height"]),
                        row["url"],
                        row["photographer"],
                        row["photographer_url"],
                        int(row["photographer_id"]),
                        row.get("avg_color") or None,
                        json.dumps(src),
                        row["alt"],
                        row["photographer"].lower().strip(),
                        row["alt"].lower().strip(),
                    )
                    # asyncpg returns e.g. "INSERT 0 1" or "UPDATE 1"
                    if result.startswith("INSERT"):
                        inserted += 1
                    else:
                        updated += 1
                except Exception as exc:
                    errors += 1
                    print(f"  Row id={row.get('id')} failed: {exc}", file=sys.stderr)

                total = inserted + updated + errors
                if total % 100 == 0:
                    print(f"  Processed {total} rows …")

    finally:
        await conn.close()

    print(
        f"\nImport complete: {inserted} inserted, {updated} updated, {errors} errors."
    )


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    try:
        asyncio.run(import_photos(path))
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
