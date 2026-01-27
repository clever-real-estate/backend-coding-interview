from photos.models import Photo, Photographer
from rest_framework import serializers

class PhotoSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Photo
        fields = [ "origional_id",
                   "url",
                   "width",
                   "height", 
                   "photographer", 
                   "avg_color", 
                   "original_url",  # "src.original", 
                   "large2x_url",  # "src.large2x", 
                   "large_url",  # "src.large", 
                   "medium_url",  # "src.medium", 
                   "small_url",  # "src.small", 
                   "portrait_url",  # "src.portrait", 
                   "landscape_url",  # "src.landscape", 
                   "tiny_url",  # "src.tiny", 
                   "alt", 
        ]


class PhotographerSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Photographer
        fields = ["url", "name", "origional_id"]

