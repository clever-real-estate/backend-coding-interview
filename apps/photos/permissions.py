from rest_framework.permissions import SAFE_METHODS, BasePermission


class Roles:
    EDITOR = "EDITOR"
    USER = "USER"


class IsEditorOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        # Allow read-only access for authenticated users
        # Note: If permission rules grow in the future, we'd want to
        # check for the USER role here.
        if request.method in SAFE_METHODS:
            return True

        # Only allow write access for users in the EDITOR group
        return request.user.groups.filter(name=Roles.EDITOR).exists()
