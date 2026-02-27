from .base import *  # noqa: F403

DEBUG = False

SECRET_KEY = "change-me-to-something-very-long-and-secret"

# Lower all throttle limits to 5/min so tests only need 6 requests
# instead of the production-sized limits (60–1000/min).
REST_FRAMEWORK = {
    **REST_FRAMEWORK,  # type: ignore[name-defined]  # noqa: F405
    "DEFAULT_THROTTLE_RATES": {
        **REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"],  # type: ignore[name-defined]  # noqa: F405
        RateThrottleScopes.PHOTOS: "5/min",  # type: ignore[name-defined]  # noqa: F405
        RateThrottleScopes.PHOTOGRAPHERS: "5/min",  # type: ignore[name-defined]  # noqa: F405
        RateThrottleScopes.IMPORT_JOBS: "5/min",  # type: ignore[name-defined]  # noqa: F405
    },
}

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}

WHITENOISE_AUTOREFRESH = True
STORAGES = {
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}
