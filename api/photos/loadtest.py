import csv
import sqlite3
import time

from tqdm import tqdm


def load_data(csv_path="photos_loadtest.csv", batch_size=100_000):
    start_time = time.time()

    conn = sqlite3.connect("db.sqlite3")
    cur = conn.cursor()

    photographer_map = {}  # photographer_id -> {id, name, url}
    with open(csv_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for r in tqdm(reader, desc="Collecting photographers"):
            pid = int(r["photographer_id"])
            if pid not in photographer_map:
                photographer_map[pid] = {
                    "id": pid,
                    "pexels_id": pid,  # duplicated ok, only testing load
                    "name": r["photographer"],
                    "url": r["photographer_url"],
                }

    # bulk insert photographers
    print(photographer_map.values())
    photographers = list(photographer_map.values())
    conn.execute("BEGIN TRANSACTION;")
    cur.executemany(
        """
        INSERT INTO photos_photographer (id, pexels_id, name, url)
        VALUES (:id, :pexels_id, :name, :url)
    """,
        photographers,
    )
    conn.commit()
    print(f"inserted {len(photographers)} photographers")

    # prepare photos rows
    rows = []
    with open(csv_path, newline="", encoding="utf-8") as csvfile:
        reader = list(csv.DictReader(csvfile))
        total_rows = len(reader)
        for r in tqdm(reader, total=total_rows, desc="Preparing photo rows"):
            rows.append(
                {
                    "pexels_id": int(r["id"]),
                    "width": int(r["width"]),
                    "height": int(r["height"]),
                    "url": r["url"],
                    "photographer_id": int(r["photographer_id"]),
                    "avg_color": r["avg_color"],
                    "src_original": r["src.original"],
                    "alt": r["alt"],
                }
            )

    # insert photos in batches
    conn.execute("BEGIN TRANSACTION;")
    for i in tqdm(range(0, len(rows), batch_size), desc="Inserting photos"):
        batch = rows[i : i + batch_size]
        cur.executemany(
            f"""
            INSERT INTO photos_photo (
                pexels_id, width, height, url,
                photographer_id, avg_color, src_original, alt,
                created_at, updated_at
            ) VALUES (
                :pexels_id, :width, :height, :url,
                :photographer_id, :avg_color, :src_original, :alt,
                CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            )
        """,
            batch,
        )
    conn.commit()
    conn.close()

    # summary
    elapsed = time.time() - start_time
    hours = int(elapsed // 3600)
    minutes = int((elapsed % 3600) // 60)
    seconds = int(elapsed % 60)

    print(f"Inserted {len(rows)} photos and {len(photographers)} photographers")
    print(f"Total time taken: {hours}h {minutes}m {seconds}s")


if __name__ == "__main__":
    load_data("photos_loadtest.csv")
