"""
Factories for creating test data.
"""

import factory
from django.utils import timezone
from factory import fuzzy

from apps.photos.models import Photo, Photographer, PhotoVariant


class PhotographerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Photographer

    external_id = factory.Sequence(lambda n: n)
    name = factory.Faker("name")
    profile_url = factory.Faker("url")
    updated_at = factory.LazyFunction(timezone.now)
    created_at = factory.LazyFunction(timezone.now)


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
    created_at = factory.LazyFunction(timezone.now)


class PhotoVariantFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PhotoVariant

    variant_type = factory.Sequence(
        lambda n: list(PhotoVariant.VariantType.values)[n % len(PhotoVariant.VariantType.values)]
    )
    image_url = factory.Faker("url")
    updated_at = factory.LazyFunction(timezone.now)
    created_at = factory.LazyFunction(timezone.now)
