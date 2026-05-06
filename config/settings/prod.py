import os

from .base import *  # noqa

# Production settings for Cloud Run.
#
# Follows the ARC convention (see arc/PIALink/settings.py) of committing
# non-database configuration directly in settings rather than wiring it through
# GitHub Variables or Secret Manager. Per-environment database config is supplied
# by env.prod.yaml at deploy time. This module does not touch models, APIs,
# database routing, or the schema-ownership guards in base.py.

DEBUG = False

# Committed signing key, matching ARC's "SECRET_KEY in settings" convention.
# `or` (not getenv default) so an empty env value still falls back.
SECRET_KEY = os.getenv('SECRET_KEY') or 'django-insecure-replace-me-with-your-own-secret-key'

# Same Google Cloud Storage buckets as ARC.
GS_PUBLIC_BUCKET_NAME = os.getenv('GS_PUBLIC_BUCKET_NAME') or 'your-public-bucket.appspot.com'
GS_PRIVATE_BUCKET_NAME = os.getenv('GS_PRIVATE_BUCKET_NAME') or 'your-private-bucket'

# Cloud Run terminates TLS at its proxy and forwards the scheme in this header.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Deployed SPA origin (arc-frontend on Cloud Run). Committed here per the ARC
# convention of keeping non-DB config in settings; override with the
# CORS_ALLOWED_ORIGINS env var if the frontend URL changes. Dedupe preserves
# the localhost dev origins inherited from base.
FRONTEND_ORIGIN = 'https://your-frontend.example.com'
CORS_ALLOWED_ORIGINS = list(dict.fromkeys([*CORS_ALLOWED_ORIGINS, FRONTEND_ORIGIN]))
CSRF_TRUSTED_ORIGINS = list(dict.fromkeys([*CSRF_TRUSTED_ORIGINS, FRONTEND_ORIGIN]))

# Deployed ARC (affiliate-facing) origin. Onboarding activation links point here,
# so in production they must use the real ARC domain rather than base.py's
# localhost dev default. Committed per the ARC convention; override with the
# ARC_BASE_URL env var if the domain changes.
ARC_BASE_URL = (os.getenv('ARC_BASE_URL') or 'https://your-arc-instance.example.com').rstrip('/')

# Log to stdout so Cloud Logging captures it (DJANGO_LOG_LEVEL mirrors ARC).
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {'class': 'logging.StreamHandler'},
    },
    'root': {
        'handlers': ['console'],
        'level': os.getenv('DJANGO_LOG_LEVEL', 'INFO'),
    },
}
