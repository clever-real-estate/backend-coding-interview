from rest_framework.permissions import SAFE_METHODS, BasePermission, IsAdminUser


class IsStaffOrReadOnly(BasePermission):
    """
    Custom permission:
    - Read (GET, HEAD, OPTIONS) allowed for regular user or staff
    - Write (POST, PUT, PATCH, DELETE) allowed only for staff users
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS and request.user.is_authenticated:
            return True
        return request.user and request.user.is_authenticated and request.user.is_staff
