import csv
import random

output_file = "photos_loadtest.csv"
num_rows = 10_000_000

photographer_pool = [
    "Ryan Johnson",
    "Ashley Rhea",
    "Ciara Kelley",
    "Austin Johnson",
    "Layla Cornelius",
    "Junior",
    "Hank",
    "Luna",
    "Tsubome",
    "Freya",
]

# Assign a unique photographer_id starting at 1
photographer_id_map = {name: idx + 1 for idx, name in enumerate(photographer_pool)}

# Dummy template for URLs and other fields
dummy_record = {
    "width": 3888,
    "height": 5184,
    "url": "https://www.pexels.com/photo/a-small-island-surrounded-by-trees-in-the-middle-of-a-lake-21751820/",
    "avg_color": "#333831",
    "src_original": "https://images.pexels.com/photos/21751820/pexels-photo-21751820.jpeg",
    "alt": "A small island surrounded by trees in the middle of a lake",
}

headers = [
    "id",
    "width",
    "height",
    "url",
    "photographer",
    "photographer_url",
    "photographer_id",
    "avg_color",
    "src.original",
    "alt",
]

with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=headers)
    writer.writeheader()

    for i in range(1, num_rows + 1):
        photographer = random.choice(photographer_pool)
        record = {
            "id": i,
            "width": dummy_record["width"],
            "height": dummy_record["height"],
            "url": dummy_record["url"],
            "photographer": photographer,
            "photographer_url": f"https://www.pexels.com/@{photographer.replace(' ', '-').lower()}/",
            "photographer_id": photographer_id_map[photographer],
            "avg_color": dummy_record["avg_color"],
            "src.original": dummy_record["src_original"],
            "alt": dummy_record["alt"],
        }
        writer.writerow(record)

print(f"CSV file '{output_file}' with {num_rows} rows generated.")
