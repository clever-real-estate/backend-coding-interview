from rest_framework.throttling import SimpleRateThrottle

from config.settings.base import RateThrottleScopes


class _UserKeyedThrottle(SimpleRateThrottle):
    """
    Base throttle keyed on the authenticated user's PK.
    Falls back to client IP for anonymous requests.

    Each subclass declares its own ``scope``, giving every resource group
    its own independent bucket — exhausting one scope never affects another.
    """

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            ident = str(request.user.pk)
        else:
            ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ObtainTokenThrottle(_UserKeyedThrottle):
    """
    Keyed on the submitted ``username`` field.

    Each target account gets its own bucket regardless of source IP,
    preventing distributed brute-force attacks. Falls back to IP when
    no username is present (e.g. a malformed request).
    """

    scope = RateThrottleScopes.OBTAIN_TOKEN

    def get_cache_key(self, request, view):
        username = (request.data.get("username") or "").strip().lower()
        ident = username or self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class RefreshTokenThrottle(_UserKeyedThrottle):
    """
    Keyed on the ``user_id`` claim decoded from the submitted refresh JWT
    (signature intentionally not verified — we only need identity).

    Falls back to IP for non-JWT or otherwise unparseable inputs so that
    malformed requests are still rate-limited.
    """

    scope = RateThrottleScopes.REFRESH_TOKEN

    def get_cache_key(self, request, view):
        from rest_framework_simplejwt.state import token_backend

        refresh_str = (request.data.get("refresh") or "").strip()
        try:
            payload = token_backend.decode(refresh_str, verify=False)
            ident = str(payload.get("user_id") or "")
            if not ident:
                raise ValueError("no user_id in token payload")
        except Exception:
            ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class PhotosThrottle(_UserKeyedThrottle):
    """Independent per-user bucket for /photos/ and /photos/{id}/variants/."""

    scope = RateThrottleScopes.PHOTOS


class PhotographersThrottle(_UserKeyedThrottle):
    """Independent per-user bucket for /photographers/."""

    scope = RateThrottleScopes.PHOTOGRAPHERS


class ImportJobsThrottle(_UserKeyedThrottle):
    """Independent per-user bucket for /import-jobs/ and its nested sub-resources."""

    scope = RateThrottleScopes.IMPORT_JOBS
