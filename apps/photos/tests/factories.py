"""
Factories for creating test data.
"""

import factory
from django.utils import timezone
from factory import fuzzy

from apps.photos.models import ImportJob, ImportJobError, Photo, Photographer, PhotoVariant


class PhotographerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Photographer

    external_id = factory.Sequence(lambda n: n)
    name = factory.Faker("name")
    profile_url = factory.Faker("url")
    updated_at = factory.LazyFunction(timezone.now)


class PhotoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Photo

    external_id = factory.Sequence(lambda n: 10000 + n)
    original_width = fuzzy.FuzzyInteger(800, 3000)
    original_height = fuzzy.FuzzyInteger(600, 2400)
    source_page_url = factory.Faker("url")
    avg_color = factory.Faker("hex_color")
    alt = factory.Faker("sentence", nb_words=5)
    photographer = factory.SubFactory(PhotographerFactory)
    updated_at = factory.LazyFunction(timezone.now)


class PhotoVariantFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PhotoVariant

    variant_type = factory.Sequence(
        lambda n: list(PhotoVariant.VariantType.values)[n % len(PhotoVariant.VariantType.values)]
    )
    image_url = factory.Faker("url")
    updated_at = factory.LazyFunction(timezone.now)


class ImportJobFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ImportJob

    status = factory.Iterator(
        [
            ImportJob.Status.PENDING,
            ImportJob.Status.PROCESSING,
            ImportJob.Status.COMPLETE,
            ImportJob.Status.FAILED,
        ]
    )
    total_rows = fuzzy.FuzzyInteger(0, 1000)
    processed_rows = fuzzy.FuzzyInteger(0, 1000)
    error_count = fuzzy.FuzzyInteger(0, 100)
    started_at = factory.LazyFunction(timezone.now)
    completed_at = factory.LazyFunction(timezone.now)

    updated_at = factory.LazyFunction(timezone.now)


class ImportJobErrorFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ImportJobError

    import_job = factory.SubFactory(ImportJobFactory)
    csv_row_number = factory.Sequence(lambda n: n + 2)
    external_id = factory.Sequence(lambda n: str(n))
    error_message = factory.Faker("sentence")
