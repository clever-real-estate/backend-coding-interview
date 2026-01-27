from photos.models import Photo, Photographer
from rest_framework import serializers

class PhotoSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Photo
        fields = [ "url",
                   "width",
                   "height", 
                   "photographer", 
                   "avg_color", 
                   "src.original", 
                   "src.large2x", 
                   "src.large", 
                   "src.medium", 
                   "src.small", 
                   "src.portrait", 
                   "src.landscape", 
                   "src.tiny", 
                   "alt", 
        ]


class PhotographerSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Photographer
        fields = ["url", "name"]

