from django.db import models

class Photo(models.Model):
	pexels_id = models.IntegerField()
	width = models.IntegerField()
	height = models.IntegerField()
	url = models.URLField(max_length=2000, blank=False, null=False)
	photographer = models.CharField(max_length=255, blank=False, null=False)
	photographer_url = models.URLField(max_length=2000, blank=False, null=False)
	photographer_id = models.IntegerField()
	avg_color = models.URLField(max_length=2000, blank=False, null=False)
	src_original = models.URLField(max_length=2000, blank=False, null=False)
	alt = models.CharField(max_length=255, blank=False, null=False)

	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"Photo {self.pexels_id} - {self.url}"
