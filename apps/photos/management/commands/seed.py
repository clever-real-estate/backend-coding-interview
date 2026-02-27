import random
import time
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import cpu_count
from typing import TYPE_CHECKING

from django.core.management.base import BaseCommand
from django.db import connection, transaction
from faker import Faker

if TYPE_CHECKING:
    from apps.photos.models import Photographer


# ============================================================
# Configuration
# ============================================================

MODE_REFRESH = "refresh"
MODE_CLEAR = "clear"

SIZE_CONFIG: dict[str, dict[str, int]] = {
    "small": {"photographers": 25, "photos": 500},
    "medium": {"photographers": 100, "photos": 10_000},
    "large": {"photographers": 500, "photos": 100_000},
    "ludicrous": {"photographers": 2_000, "photos": 1_000_000},
}


# ============================================================
# Progress Utility
# ============================================================


class Progress:
    def __init__(self, total: int):
        self.total = total
        self.current = 0
        self.start = time.time()

    def update(self, amount: int):
        self.current += amount
        elapsed = time.time() - self.start
        rate = self.current / elapsed if elapsed else 0
        percent = (self.current / self.total) * 100
        print(
            f"\rProgress: {self.current:,}/{self.total:,} ({percent:5.1f}%) | {rate:,.0f} rows/sec",
            end="",
            flush=True,
        )

    def finish(self):
        elapsed = time.time() - self.start
        print()
        print(f"Completed in {elapsed:.2f}s")


# ============================================================
# Command
# ============================================================


class Command(BaseCommand):
    help = (
        "Seed database with realistic heavy-tail distributed data. See --help for timing details."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--mode",
            choices=[MODE_REFRESH, MODE_CLEAR],
            default=MODE_REFRESH,
            help="refresh: clear and re-seed database | clear: delete all data",
        )
        parser.add_argument(
            "--size",
            choices=list(SIZE_CONFIG.keys()),
            default="small",
            help="Dataset sizes & time required: small (~1s), medium (~5s), large (~44s), ludicrous (~7m)",
        )
        parser.add_argument(
            "--seed",
            type=int,
            help="Optional deterministic seed for reproducible results",
        )

    def handle(self, *args, **options):
        mode = options["mode"]
        size = options["size"]
        seed = options.get("seed")

        if seed is not None:
            random.seed(seed)
            Faker.seed(seed)

        if mode == MODE_CLEAR:
            clear_data()
            self.stdout.write(self.style.SUCCESS("Database cleared."))
            return

        config = SIZE_CONFIG[size]
        self.stdout.write(
            f"Seeding ({size}) → {config['photographers']} photographers, {config['photos']} photos"
        )

        seed_database(
            num_photographers=config["photographers"],
            num_photos=config["photos"],
        )

        self.stdout.write(self.style.SUCCESS("Seeding complete."))


# ============================================================
# Core Logic
# ============================================================


def clear_data():
    """
    Use TRUNCATE for performance. Much faster than delete()
    for large datasets.
    """
    with connection.cursor() as cursor:
        cursor.execute("""
            TRUNCATE TABLE
                photos_photovariant,
                photos_photo,
                photos_photographer,
                photos_importjob
            RESTART IDENTITY CASCADE;
        """)


def seed_database(*, num_photographers: int, num_photos: int):
    faker = Faker()

    clear_data()

    photographers = create_photographers(num_photographers, faker)

    distribution = generate_heavy_tail_distribution(
        total_photos=num_photos,
        num_photographers=num_photographers,
        whale_ratio=0.02,
        whale_photo_share=0.90,
    )

    create_photos_with_variants(
        photographers=photographers,
        distribution=distribution,
    )


# ============================================================
# Photographer Creation
# ============================================================


def create_photographers(count: int, faker: Faker) -> list[Photographer]:
    from apps.photos.models import Photographer

    start_external_id = random.randint(1_000_000, 9_000_000)

    batch = [
        Photographer(
            external_id=start_external_id + i,
            name=faker.name(),
            profile_url=faker.url(),
        )
        for i in range(count)
    ]

    return Photographer.objects.bulk_create(batch, batch_size=1000)


# ============================================================
# Heavy-Tail Distribution
# ============================================================


def generate_heavy_tail_distribution(
    *,
    total_photos: int,
    num_photographers: int,
    whale_ratio: float,
    whale_photo_share: float,
) -> list[int]:
    """
    2% of photographers own 90% of photos.
    Remaining share the rest with long-tail randomness.
    """

    num_whales = max(1, int(num_photographers * whale_ratio))
    whale_total = int(total_photos * whale_photo_share)
    remaining = total_photos - whale_total

    distribution = [0] * num_photographers

    base = whale_total // num_whales
    for i in range(num_whales):
        distribution[i] = base

    for _ in range(remaining):
        idx = random.randint(num_whales, num_photographers - 1)
        distribution[idx] += 1

    random.shuffle(distribution)
    return distribution


# ============================================================
# Parallel Worker
# ============================================================


def generate_photo_and_variant_rows(args):
    photographer_id, photo_count, start_external_id, variant_types = args

    import random

    from faker import Faker

    faker = Faker()

    photo_rows = []
    variant_rows = []

    external_id = start_external_id

    for _ in range(photo_count):
        width = random.randint(800, 4000)
        height = random.randint(600, 3000)

        photo_rows.append(
            (
                external_id,
                faker.sentence(nb_words=6),
                width,
                height,
                faker.url(),
                faker.hex_color(),
                photographer_id,
            )
        )

        chosen = random.sample(
            variant_types,
            random.randint(1, len(variant_types)),
        )

        for variant_type in chosen:
            variant_rows.append(
                (
                    external_id,
                    variant_type,
                    f"https://example.com/photos/{external_id}/{variant_type}.jpg",
                )
            )

        external_id += 1

    return photo_rows, variant_rows


# ============================================================
# Streaming Insert Pipeline
# ============================================================


def chunked(iterable: Iterable, size: int):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch


def create_photos_with_variants(*, photographers, distribution):
    from apps.photos.models import Photo, PhotoVariant

    variant_types = list(PhotoVariant.VariantType.values)

    total_photos = sum(distribution)
    progress = Progress(total_photos)

    workers = max(1, cpu_count() - 1)
    photo_batch_size = 10_000
    variant_batch_size = 20_000

    external_id = random.randint(10_000_000, 90_000_000)

    tasks = []
    for photographer, count in zip(photographers, distribution, strict=False):
        tasks.append((photographer.id, count, external_id, variant_types))
        external_id += count

    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(generate_photo_and_variant_rows, t) for t in tasks]

        with transaction.atomic():
            for future in as_completed(futures):
                photo_rows, variant_rows = future.result()

                # --- INSERT PHOTOS IN BATCHES ---
                for photo_batch in chunked(photo_rows, photo_batch_size):
                    photo_objs = [
                        Photo(
                            external_id=row[0],
                            alt=row[1],
                            original_width=row[2],
                            original_height=row[3],
                            source_page_url=row[4],
                            avg_color=row[5],
                            photographer_id=row[6],
                        )
                        for row in photo_batch
                    ]

                    created_photos = Photo.objects.bulk_create(
                        photo_objs,
                        batch_size=photo_batch_size,
                    )

                    # Build mapping for this batch only
                    ext_to_pk = {photo.external_id: photo.id for photo in created_photos}

                    # --- INSERT VARIANTS FOR THIS PHOTO BATCH ---
                    relevant_variants = [row for row in variant_rows if row[0] in ext_to_pk]

                    for variant_batch in chunked(relevant_variants, variant_batch_size):
                        PhotoVariant.objects.bulk_create(
                            [
                                PhotoVariant(
                                    photo_id=ext_to_pk[row[0]],
                                    variant_type=row[1],
                                    image_url=row[2],
                                )
                                for row in variant_batch
                            ],
                            batch_size=variant_batch_size,
                        )

                progress.update(len(photo_rows))

    progress.finish()
