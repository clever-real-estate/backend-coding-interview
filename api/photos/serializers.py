from rest_framework import serializers
from photos.models import Photo


class PhotoSerializer(serializers.Serializer):
    pexels_id = serializers.IntegerField()
    width = serializers.IntegerField()
    height = serializers.IntegerField()
    url = serializers.URLField()
    photographer = serializers.CharField()
    photographer_url = serializers.URLField()
    photographer_id = serializers.IntegerField()
    avg_color = serializers.URLField()
    src_original = serializers.URLField()
    alt = serializers.CharField()

    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()