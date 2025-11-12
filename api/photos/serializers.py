from rest_framework import serializers

from photos.models import Photo


class PhotoSerializer(serializers.ModelSerializer):
    photographer = serializers.StringRelatedField(read_only=True)
    photographer_url = serializers.SerializerMethodField()

    # method fields
    large2x = serializers.SerializerMethodField()
    large = serializers.SerializerMethodField()
    medium = serializers.SerializerMethodField()
    small = serializers.SerializerMethodField()
    portrait = serializers.SerializerMethodField()
    landscape = serializers.SerializerMethodField()
    tiny = serializers.SerializerMethodField()

    class Meta:
        model = Photo
        fields = [
            "id",
            "pexels_id",
            "width",
            "height",
            "url",
            "photographer",
            "photographer_url",
            "avg_color",
            "src_original",
            "large2x",
            "large",
            "medium",
            "small",
            "portrait",
            "landscape",
            "tiny",
            "alt",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_photographer_url(self, obj):
        if obj.photographer:
            return obj.photographer.url
        return None

    def get_large2x(self, obj):
        return f"{obj.src_original}?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940"

    def get_large(self, obj):
        return f"{obj.src_original}?auto=compress&cs=tinysrgb&h=650&w=940"

    def get_medium(self, obj):
        return f"{obj.src_original}?auto=compress&cs=tinysrgb&h=350"

    def get_small(self, obj):
        return f"{obj.src_original}?auto=compress&cs=tinysrgb&h=130"

    def get_portrait(self, obj):
        return f"{obj.src_original}?auto=compress&cs=tinysrgb&fit=crop&h=1200&w=800"

    def get_landscape(self, obj):
        return f"{obj.src_original}?auto=compress&cs=tinysrgb&fit=crop&h=627&w=1200"

    def get_tiny(self, obj):
        return (
            f"{obj.src_original}?auto=compress&cs=tinysrgb&dpr=1&fit=crop&h=200&w=280"
        )
