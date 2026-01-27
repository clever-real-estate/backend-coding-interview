from django.db import models

# head -1 photos.csv
# id,width,height,url,photographer,photographer_url,photographer_id,avg_color,src.original,src.large2x,src.large,src.medium,src.small,src.portrait,src.landscape,src.tiny,alt

class Photographer(models.Model):
    name = models.CharField(max_length=200)
    url = models.CharField(max_length=200)
    origional_id = models.BigIntegerField()

class Photo(models.Model):
    origional_id = models.BigIntegerField()
    height = models.IntegerField()
    width = models.IntegerField()
    url = models.CharField(max_length=200)
    photographer = models.ForeignKey(Photographer,on_delete=models.RESTRICT)
    avg_color = models.CharField(max_length=10)
    original_url = models.CharField(max_length=200)
    large2x_url = models.CharField(max_length=200)
    large_url = models.CharField(max_length=200)
    medium_url = models.CharField(max_length=200)
    small_url = models.CharField(max_length=200)
    portrait_url = models.CharField(max_length=200)
    landscape_url = models.CharField(max_length=200)
    tiny_url = models.CharField(max_length=200)
    alt = models.CharField(max_length=200)
