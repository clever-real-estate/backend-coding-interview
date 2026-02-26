from datetime import timedelta

from .base import *  # noqa: F403
from .base import SIMPLE_JWT

DEBUG = True

SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"] = timedelta(hours=24)
SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"] = timedelta(days=30)
