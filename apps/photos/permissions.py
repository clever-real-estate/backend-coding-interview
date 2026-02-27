from typing import Final

from rest_framework.permissions import SAFE_METHODS, BasePermission


class Roles:
    """
    Central definition of application role names.
    """

    EDITOR: Final[str] = "EDITOR"
    USER: Final[str] = "USER"


class BaseAuthenticatedPermission(BasePermission):
    """
    Base permission that ensures the user is authenticated
    and provides helper methods for role checks.
    """

    def _is_authenticated(self, request) -> bool:
        user = request.user
        return bool(user and user.is_authenticated)

    def _has_role(self, request, role: str) -> bool:
        user = request.user
        return bool(self._is_authenticated(request) and user.groups.filter(name=role).exists())


class IsEditorOrReadOnly(BaseAuthenticatedPermission):
    """
    Allows authenticated users to perform safe (read-only) requests.
    Only users in the EDITOR role may perform write operations.
    """

    def has_permission(self, request, view) -> bool:
        if not self._is_authenticated(request):
            return False

        if request.method in SAFE_METHODS:
            return True

        return self._has_role(request, Roles.EDITOR)


class IsEditor(BaseAuthenticatedPermission):
    """
    Allows access only to authenticated users in the EDITOR role.
    """

    def has_permission(self, request, view) -> bool:
        return self._has_role(request, Roles.EDITOR)

