from .base import *  # noqa: F403

DEBUG = False


# Depending on our deployment strategy, we might add these:
# # Force HTTPS
# SECURE_SSL_REDIRECT = True
# SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# # HSTS — tell browsers to never use HTTP
# SECURE_HSTS_SECONDS = 31536000  # 1 year
# SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# SECURE_HSTS_PRELOAD = True

# # Cookies only over HTTPS
# SESSION_COOKIE_SECURE = True
# CSRF_COOKIE_SECURE = True
