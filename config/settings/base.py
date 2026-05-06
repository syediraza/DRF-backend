import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv('SECRET_KEY', os.getenv('DJANGO_SECRET_KEY', 'dev-only-insecure-key'))
DEBUG = os.getenv('DEBUG', os.getenv('DJANGO_DEBUG', 'False')).lower() == 'true'
ALLOWED_HOSTS = [host.strip() for host in os.getenv('DJANGO_ALLOWED_HOSTS', '*').split(',') if host.strip()]

INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'corsheaders',
    'django_extensions',
    'rest_framework',
    'django_filters',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'apps.health',
    'apps.core',
    'apps.api_core',
    'apps.client',
    'apps.broker',
    'apps.epic',
    'apps.company',
    'apps.policy',
    'apps.line',
    'apps.commissions',
    'apps.attachments',
    'apps.marketedpolicy',
    'apps.report',
    'apps.activity',
    'apps.contact',
    'apps.comulate',
    'apps.access_control',
    # Secure user onboarding (invitation approval). No models of its own —
    # reuses the core.UserRequest mirror — so it stays out of
    # FIRST_PARTY_APP_LABELS and owns no schema.
    'apps.onboarding',
]

# First-party app labels. ARC (the legacy monolith) is the SOLE owner of the
# database schema and migration history for these apps. arc-backend shares the
# same database but must NEVER create or apply migrations against it.
FIRST_PARTY_APP_LABELS = frozenset({
    'core',
    'client',
    'broker',
    'epic',
    'company',
    'policy',
    'line',
    'commissions',
    'attachments',
    'marketedpolicy',
    'report',
    'activity',
    'contact',
    'comulate',
    'access_control',
})

# Admin RBAC config (mirrors ARC's ARC_ACCESS_CONTROL). ARC owns the schema and
# seed data; arc-backend only reads/writes rows.
ARC_ACCESS_CONTROL = {
    # During rollout, is_staff users WITHOUT any UserAccessRole keep full access
    # so admins aren't locked out before roles are assigned. Flip to False once
    # admin staff have roles (Phase 3 enforcement relies on this bridge).
    'LEGACY_STAFF_FULL_ACCESS': True,
    # Cross-process/cross-worker permission-cache staleness bound, in seconds.
    # Kept short because arc-backend and ARC do not share a cache backend, so a
    # change made in one process is only guaranteed visible in the other after
    # this TTL. Lower = fresher enforcement, more DB reads.
    'CACHE_PERMISSIONS_TTL': 60,
    'LOG_SENSITIVE_ACTIONS': True,
}

# CorsMiddleware must run before CommonMiddleware so CORS headers are added
# to every response (including preflight short-circuits and redirects).
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# --- CORS -----------------------------------------------------------------
# The SPA frontend calls the API from a different origin and sends
# credentials (axios withCredentials), so the browser requires an explicit
# allowlist (wildcards are rejected for credentialed requests) plus
# Access-Control-Allow-Credentials. OPTIONS preflight is handled by
# CorsMiddleware automatically. Only the /api/ surface needs CORS.
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        'CORS_ALLOWED_ORIGINS',
        'http://localhost:5173,http://127.0.0.1:5173',
    ).split(',')
    if origin.strip()
]
CORS_ALLOW_CREDENTIALS = True
CORS_URLS_REGEX = r'^/api/.*$'

# Required by Django for cross-origin unsafe requests; defaults to the CORS
# allowlist unless explicitly overridden.
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv('CSRF_TRUSTED_ORIGINS', '').split(',')
    if origin.strip()
] or list(CORS_ALLOWED_ORIGINS)

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

TEMPLATES = []

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=int(os.getenv('JWT_ACCESS_TOKEN_MINUTES', '15'))),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=int(os.getenv('JWT_REFRESH_TOKEN_DAYS', '7'))),
    'ROTATE_REFRESH_TOKENS': os.getenv('JWT_ROTATE_REFRESH', 'True').lower() == 'true',
    'BLACKLIST_AFTER_ROTATION': os.getenv('JWT_BLACKLIST_AFTER_ROTATION', 'True').lower() == 'true',
    'AUTH_HEADER_TYPES': ('Bearer',),
}

SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'
SESSION_COOKIE_NAME = 'arc_sessionid'

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'apps.api_core.auth_api.authentication.ImpersonationJWTAuthentication',
    ],
    # Fail closed: any view that forgets permission_classes still requires a
    # valid token instead of defaulting to AllowAny. Admin endpoints additionally
    # apply HasFeaturePermission; public endpoints opt out with AllowAny.
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 25,
}

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', os.getenv('POSTGRES_DB', 'arc_backend')),
        'USER': os.getenv('DB_USER', os.getenv('POSTGRES_USER', 'postgres')),
        'PASSWORD': os.getenv('DB_PASSWORD', os.getenv('POSTGRES_PASSWORD', '')),
        'HOST': os.getenv('DB_HOST', os.getenv('POSTGRES_HOST', 'localhost')),
        'PORT': os.getenv('DB_PORT', os.getenv('POSTGRES_PORT', '5432')),
        'CONN_MAX_AGE': int(os.getenv('DB_CONN_MAX_AGE', '60')),
        'OPTIONS': {
            'connect_timeout': int(os.getenv('DB_CONNECT_TIMEOUT', '10')),
            'application_name': os.getenv('DB_APPLICATION_NAME', 'arc-backend'),
            'sslmode': os.getenv('DB_SSLMODE', 'prefer'),
        },
    }
}

# --- Schema-ownership safety guards (defense in depth) -------------------
# arc-backend is a read/write API client of a database owned exclusively by the
# legacy ARC monolith. Three independent guards ensure it can never create or
# modify schema:
#
#   1. MIGRATION_MODULES disables migration discovery for every first-party app,
#      so `makemigrations` and `migrate` have nothing to generate or apply.
#   2. ExistingSchemaSafetyRouter.allow_migrate() refuses every schema operation
#      at the router level, regardless of command or app.
#   3. Every first-party model declares `managed = False` (see models.py), so
#      even `migrate --run-syncdb` will not attempt to create their tables.
#
# Disabling migrations for first-party apps. Setting an app's migration module
# to None makes Django treat its models as "already in sync", so makemigrations
# reports no changes and migrate becomes a no-op for them.
MIGRATION_MODULES = {label: None for label in FIRST_PARTY_APP_LABELS}

# Hard block on any schema-altering migration operation. There is no opt-out:
# schema changes must be made in the ARC repository.
DATABASE_ROUTERS = ['config.db_router.ExistingSchemaSafetyRouter']

LANGUAGE_CODE = 'en-us'
TIME_ZONE = os.getenv('TIME_ZONE', 'UTC')
USE_I18N = True
USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'core.User'

MEDIA_ROOT = os.getenv('MEDIA_ROOT', str(BASE_DIR / 'media'))
MEDIA_URL = '/media/'

LOGIN_URL = os.getenv('LOGIN_URL', '/accounts/login/')
LOGIN_REDIRECT_URL = os.getenv('LOGIN_REDIRECT_URL', '/')

GS_PUBLIC_BUCKET_NAME = os.getenv('GS_PUBLIC_BUCKET_NAME', '')
GS_PRIVATE_BUCKET_NAME = os.getenv('GS_PRIVATE_BUCKET_NAME', '')
GS_PROJECT_ID = os.getenv('GS_PROJECT_ID', 'your-gcp-project')
GS_AUTO_CREATE_BUCKET = True
GS_DEFAULT_ACL = 'publicRead'

STORAGES = {
    'default': {
        'BACKEND': 'config.storages.PrivateMediaStorage' if GS_PRIVATE_BUCKET_NAME else 'django.core.files.storage.FileSystemStorage',
    },
}

# Load GCP credentials from JSON file if it exists
_gcp_creds_path = str(BASE_DIR / 'gcp-service-account.json')
if os.path.exists(_gcp_creds_path):
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = _gcp_creds_path

DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'webmaster@localhost')

# --- Email (SMTP) ---------------------------------------------------------
# Invitation / onboarding emails are sent over SMTP. test.py overrides this
# with the locmem backend so tests assert against mail.outbox.
EMAIL_BACKEND = os.getenv(
    'EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend'
)
EMAIL_HOST = os.getenv('EMAIL_HOST', 'localhost')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_USE_SSL = os.getenv('EMAIL_USE_SSL', 'False').lower() == 'true'
EMAIL_TIMEOUT = int(os.getenv('EMAIL_TIMEOUT', '15'))

# --- Onboarding / invitations --------------------------------------------
# Invited affiliate users set their password on an ARC (affiliate-facing) page,
# so invite links point at ARC, not the admin SPA.
ARC_BASE_URL = os.getenv('ARC_BASE_URL', 'http://localhost:8000').rstrip('/')
INVITE_TOKEN_TTL_HOURS = int(os.getenv('INVITE_TOKEN_TTL_HOURS', '72'))

# Master switch for actually delivering onboarding emails (invite / approval
# notification / rejection). Default OFF so the feature can be demoed without
# sending real email — the emails are still fully rendered and previewable in
# the portal. Set SEND_ONBOARDING_EMAILS=true to deliver for real.
SEND_ONBOARDING_EMAILS = os.getenv('SEND_ONBOARDING_EMAILS', 'false').lower() == 'true'

# --- Impersonation (portal JWT) ------------------------------------------
# Impersonation tokens are deliberately short-lived versus normal sessions.
IMPERSONATION_TOKEN_TTL_MINUTES = int(
    os.getenv('IMPERSONATION_TOKEN_TTL_MINUTES', '30')
)

ENVIRONMENT = os.getenv('APP_ENV', os.getenv('ENVIRONMENT', 'local'))

EPIC_API_KEY = os.getenv('EPIC_API_KEY', '')
EPIC_API_SECRET = os.getenv('EPIC_API_SECRET', '')
EPIC_API_URL = os.getenv('EPIC_API_URL', 'https://api.example-vendor.com')

SDK_MAX_THREADS = int(os.getenv('SDK_MAX_THREADS', '3'))
SYNC_HOURS = int(os.getenv('SYNC_HOURS', '4'))

EPIC_ATTACHMENTS_FOLDER = os.getenv('EPIC_ATTACHMENTS_FOLDER', 'ARC Accessible')

DEFAULT_ADDRESS = os.getenv('DEFAULT_ADDRESS', '')

YOUTUBE_CHANNEL_ID = os.getenv('YOUTUBE_CHANNEL_ID', '')
EPIC_TOKEN = os.getenv('EPIC_TOKEN', '')

ASK_KODIAK_API_KEY = os.getenv('ASK_KODIAK_API_KEY', '')
ASK_KODIAK_API_GROUPID = os.getenv('ASK_KODIAK_API_GROUPID', '')
ASK_KODIAK_API_URL = os.getenv('ASK_KODIAK_API_URL', 'https://api.example-vendor.com/v2/')

try:
    from google.cloud import bigquery

    bq_client = bigquery.Client()
except Exception:  # pragma: no cover - optional for local / missing GCP creds
    bq_client = None
