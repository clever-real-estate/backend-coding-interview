from django.contrib import admin

from .models import Photo, Photographer


@admin.register(Photographer)
class PhotographerAdmin(admin.ModelAdmin):
    list_display = ("pexels_id", "name", "url")
    search_fields = ("name", "pexels_id")
    ordering = ("name",)


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = (
        "pexels_id",
        "photographer",
        "width",
        "height",
        "url",
        "avg_color",
        "created_at",
    )
    search_fields = ("pexels_id", "alt", "photographer__name")
    list_filter = ("photographer", "avg_color", "created_at")
    ordering = ("-created_at",)
    autocomplete_fields = ("photographer",)
