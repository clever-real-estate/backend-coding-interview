from django.db import models


class Photographer(models.Model):
    pexels_id = models.IntegerField(unique=True)
    name = models.CharField(max_length=255, blank=False, null=False)
    url = models.URLField(max_length=2000, blank=False, null=False)

    def __str__(self):
        return f"{self.name}"


class Photo(models.Model):
    pexels_id = models.IntegerField(unique=True)
    width = models.IntegerField()
    height = models.IntegerField()
    url = models.URLField(max_length=2000, blank=False, null=False)
    photographer = models.ForeignKey(Photographer, on_delete=models.CASCADE)
    avg_color = models.CharField(max_length=7)
    src_original = models.URLField(max_length=2000, blank=False, null=False)
    alt = models.CharField(max_length=255, blank=False, null=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Photo {self.pexels_id} - {self.url}"
