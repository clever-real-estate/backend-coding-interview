from django.contrib import admin

from .models import ImportJob, Photo, Photographer, PhotoVariant


class VariantInline(admin.TabularInline):
    model = PhotoVariant
    extra = 0


class PhotoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "external_id",
        "source_page_url",
        "photographer",
        "original_width",
        "original_height",
        "alt",
    )
    search_fields = ("external_id", "alt", "photographer__name", "source_page_url")
    list_filter = ("photographer",)
    inlines = [VariantInline]


class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 0


class PhotographerAdmin(admin.ModelAdmin):
    list_display = ("external_id", "name")
    search_fields = ("external_id", "name")
    inlines = [PhotoInline]


admin.site.register(ImportJob)
admin.site.register(Photographer, PhotographerAdmin)
admin.site.register(Photo, PhotoAdmin)
admin.site.register(PhotoVariant)
