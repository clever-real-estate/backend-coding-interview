import django_filters
from .models import ImportJob, Photo, Photographer

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import ValidationError


class StrictDjangoFilterBackend(DjangoFilterBackend):
    def filter_queryset(self, request, queryset, view):
        filterset = self.get_filterset(request, queryset, view)

        if filterset is None:
            return queryset

        # Collect declared filter names
        allowed_filters = set(filterset.filters.keys())

        # Query params provided
        provided_filters = set(request.query_params.keys())

        # Remove known non-filter params
        provided_filters -= {"page", "page_size", "ordering", "search"}

        unknown_filters = provided_filters - allowed_filters

        if unknown_filters:
            raise ValidationError(
                {"detail": f"Unknown query parameter(s): {', '.join(unknown_filters)}"}
            )

        if not filterset.is_valid():
            raise ValidationError(filterset.errors)

        return filterset.qs


class PhotoFilter(django_filters.FilterSet):
    photographer_id = django_filters.NumberFilter(field_name="photographer_id")
    import_job_id = django_filters.NumberFilter(field_name="import_job_id")
    external_id = django_filters.NumberFilter(field_name="external_id")
    photographer_name = django_filters.CharFilter(
        field_name="photographer__name", lookup_expr="icontains"
    )

    min_width = django_filters.NumberFilter(field_name="original_width", lookup_expr="gte")

    max_width = django_filters.NumberFilter(field_name="original_width", lookup_expr="lte")

    min_height = django_filters.NumberFilter(field_name="original_height", lookup_expr="gte")

    max_height = django_filters.NumberFilter(field_name="original_height", lookup_expr="lte")

    class Meta:
        model = Photo
        fields = []


class PhotographerFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    url = django_filters.CharFilter(field_name="profile_url", lookup_expr="icontains")
    external_id = django_filters.NumberFilter(field_name="external_id")

    class Meta:
        model = Photographer
        fields = []


class ImportJobFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status", lookup_expr="iexact")
    min_error_count = django_filters.NumberFilter(field_name="error_count", lookup_expr="gte")

    class Meta:
        model = ImportJob
        fields = []
