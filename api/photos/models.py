from django.db import models
from django.db.models import Index
from django.db.models.functions import Lower


class Photographer(models.Model):
    pexels_id = models.IntegerField(unique=True, db_index=True)
    name = models.CharField(max_length=255, blank=False, null=False)
    url = models.URLField(max_length=2000, blank=False, null=False)

    class Meta:
        indexes = [
            Index(Lower("name"), name="idx_photographer_name_ci"),
        ]

    def __str__(self):
        return f"{self.name}"


class Photo(models.Model):
    pexels_id = models.IntegerField(unique=True, db_index=True)
    width = models.IntegerField()
    height = models.IntegerField()
    url = models.URLField(max_length=2000, blank=False, null=False)
    photographer = models.ForeignKey(Photographer, on_delete=models.CASCADE)
    avg_color = models.CharField(max_length=7)
    src_original = models.URLField(max_length=2000, blank=False, null=False)
    alt = models.CharField(max_length=255, blank=False, null=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            Index(Lower("alt"), name="idx_photo_alt_ci"),
        ]

    def __str__(self):
        return f"Photo {self.pexels_id} - {self.url}"
