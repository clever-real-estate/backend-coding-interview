from datetime import timedelta
from pathlib import Path
from typing import final

from decouple import Csv, config

# ============================================================
# Core
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", cast=bool, default=False)

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    cast=Csv(post_process=list),
    default="",
)


# ============================================================
# Applications
# ============================================================

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "drf_spectacular",
    "django_filters",
]

LOCAL_APPS = [
    "apps.photos",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS


# ============================================================
# Middleware
# ============================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ============================================================
# URLs / WSGI
# ============================================================

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"


# ============================================================
# Database
# ============================================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME"),
        "USER": config("DB_USER"),
        "PASSWORD": config("DB_PASSWORD"),
        "HOST": config("DB_HOST"),
        "PORT": config("DB_PORT"),
    }
}


# ============================================================
# Django REST Framework
# ============================================================


class RateThrottleScopes:
    ANON: final[str] = "anon"
    USER: final[str] = "user"
    OBTAIN_TOKEN: final[str] = "obtain_token"
    REFRESH_TOKEN: final[str] = "refresh_token"
    PHOTOS: final[str] = "photos"
    PHOTOGRAPHERS: final[str] = "photographers"
    IMPORT_JOBS: final[str] = "import_jobs"


REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "config.pagination.StandardResultsSetPagination",
    "DEFAULT_FILTER_BACKENDS": [
        "rest_framework.filters.SearchFilter",
        "apps.photos.filters.StrictDjangoFilterBackend",
        "rest_framework.filters.OrderingFilter",
    ],
    "EXCEPTION_HANDLER": "config.exceptions.custom_exception_handler",
    # Throttling — backed by the shared Redis cache defined below.
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        RateThrottleScopes.ANON: config("THROTTLE_ANON", default="20/min"),
        RateThrottleScopes.USER: config("THROTTLE_USER", default="1000/min"),
        # Auth endpoints — strict brute-force protection.
        RateThrottleScopes.OBTAIN_TOKEN: config("THROTTLE_OBTAIN_TOKEN", default="5/min"),
        RateThrottleScopes.REFRESH_TOKEN: config("THROTTLE_REFRESH_TOKEN", default="5/min"),
        # Resource endpoints — independent per-user buckets per group.
        RateThrottleScopes.PHOTOS: config("THROTTLE_PHOTOS", default="60/min"),
        RateThrottleScopes.PHOTOGRAPHERS: config("THROTTLE_PHOTOGRAPHERS", default="60/min"),
        RateThrottleScopes.IMPORT_JOBS: config("THROTTLE_IMPORT_JOBS", default="20/min"),
    },
}


# ============================================================
# Cache (Redis)
# ============================================================

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": config("REDIS_URL", default="redis://localhost:6379/0"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    }
}


# ============================================================
# JWT
# ============================================================

JWT_ACCESS_MINUTES = config("JWT_ACCESS_MINUTES", cast=int, default=5)
JWT_REFRESH_DAYS = config("JWT_REFRESH_DAYS", cast=int, default=1)

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=JWT_ACCESS_MINUTES),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=JWT_REFRESH_DAYS),
}


# ============================================================
# API Schema
# ============================================================
_DOCS_DIR = BASE_DIR / "config" / "open_api_docs"

_API_DESCRIPTION = (_DOCS_DIR / "api_description.md").read_text()
_TAG_AUTH = (
    (_DOCS_DIR / "tag_auth.md")
    .read_text()
    .replace("{{JWT_ACCESS_MINUTES}}", str(JWT_ACCESS_MINUTES))
    .replace("{{JWT_REFRESH_DAYS}}", str(JWT_REFRESH_DAYS))
)
_TAG_PHOTOS = (_DOCS_DIR / "tag_photos.md").read_text()
_TAG_PHOTOGRAPHERS = (_DOCS_DIR / "tag_photographers.md").read_text()
_TAG_PHOTO_VARIANTS = (_DOCS_DIR / "tag_photo_variants.md").read_text()
_TAG_IMPORT_JOBS = (_DOCS_DIR / "tag_import_jobs.md").read_text()
_TAG_SCHEMAS = (_DOCS_DIR / "tag_schemas.md").read_text()

SPECTACULAR_SETTINGS = {
    "TITLE": "Photo Management API",
    "DESCRIPTION": _API_DESCRIPTION,
    "VERSION": "1.0.0",
    # Exclude the schema endpoint itself from the generated spec
    "SERVE_INCLUDE_SCHEMA": False,
    "POSTPROCESSING_HOOKS": [
        "drf_spectacular.hooks.postprocess_schema_enums",
    ],
    # Tags control sidebar order in ReDoc / Swagger.
    # Auth goes first so new consumers can authenticate before exploring resources.
    "TAGS": [
        {"name": "auth", "description": _TAG_AUTH},
        {"name": "photos", "description": _TAG_PHOTOS},
        {"name": "photographers", "description": _TAG_PHOTOGRAPHERS},
        {"name": "photo-variants", "description": _TAG_PHOTO_VARIANTS},
        {"name": "import-jobs", "description": _TAG_IMPORT_JOBS},
        {"name": "schemas", "description": _TAG_SCHEMAS},
    ],
    "SERVERS": [
        {"url": "http://localhost:8000", "description": "Local development"},
    ],
    # ReDoc UI configuration — see https://redocly.com/docs/redoc/config/
    "REDOC_UI_SETTINGS": {
        "hideDownloadButton": False,
        "sortPropsAlphabetically": True,
        "nativeScrollbars": False,
        "pathInMiddlePanel": True,
        "schemaDefinitionsTagName": "schemas",
    },
}


# ============================================================
# Templates
# ============================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ============================================================
# Authentication / Password Policy
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# ============================================================
# Internationalization
# ============================================================

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# ============================================================
# Static Files
# ============================================================

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}


# ============================================================
# Misc
# ============================================================

APPEND_SLASH = False
