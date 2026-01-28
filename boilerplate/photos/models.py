from django.db import models

# head -1 photos.csv
# id,width,height,url,photographer,photographer_url,photographer_id,avg_color,src.original,src.large2x,src.large,src.medium,src.small,src.portrait,src.landscape,src.tiny,alt

class Photographer(models.Model):
    name = models.CharField(max_length=200, unique=True)
    url = models.CharField(max_length=200, unique=True)
    id = models.BigIntegerField(unique=True, primary_key=True)

class Photo(models.Model):
    arg_names = ['id', 'width', 'height', 'url', 'photographer_name', 'photographer_url', 'photographer_id', 'avg_color', 'original_url', 'large2x_url', 'large_url', 'medium_url', 'small_url', 'portrait_url', 'landscape_url', 'tiny_url', 'alt']
    id = models.BigIntegerField(unique=True, primary_key=True)
    width = models.IntegerField()
    height = models.IntegerField()
    url = models.CharField(max_length=200,unique=True)
    photographer = models.ForeignKey(Photographer,on_delete=models.RESTRICT)
    avg_color = models.CharField(max_length=10)
    original_url = models.CharField(max_length=200, unique=True)
    large2x_url = models.CharField(max_length=200)
    large_url = models.CharField(max_length=200)
    medium_url = models.CharField(max_length=200)
    small_url = models.CharField(max_length=200)
    portrait_url = models.CharField(max_length=200)
    landscape_url = models.CharField(max_length=200)
    tiny_url = models.CharField(max_length=200)
    alt = models.CharField(max_length=200)
