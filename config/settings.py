"""Instellingen voor Typgeit; geheimen en omgevingswaarden komen uit de omgeving."""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "ja", "on"}


def env_list(name, default=""):
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


DEBUG = env_bool("TYPGEIT_DEBUG", False)

SECRET_KEY = os.environ.get("TYPGEIT_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "alleen-voor-ontwikkeling-niet-gebruiken-in-productie"  # noqa: S105
    else:
        raise ImproperlyConfigured(
            "TYPGEIT_SECRET_KEY ontbreekt. Voer deploy/setup.sh uit of zet de variabele "
            "(zie README). Voor lokale ontwikkeling kan TYPGEIT_DEBUG=1 worden gezet."
        )

ALLOWED_HOSTS = env_list("TYPGEIT_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]" if DEBUG else "")
if not DEBUG and not ALLOWED_HOSTS:
    raise ImproperlyConfigured("TYPGEIT_ALLOWED_HOSTS ontbreekt (komma-gescheiden hostnamen).")
CSRF_TRUSTED_ORIGINS = env_list("TYPGEIT_CSRF_TRUSTED_ORIGINS")

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "allauth",
    "allauth.account",
    "apps.course",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "config.middleware.MailFailureMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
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

DATA_DIR = Path(os.environ.get("TYPGEIT_DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DATA_DIR / "typgeit.sqlite3",
        "ATOMIC_REQUESTS": True,
        "OPTIONS": {
            "timeout": 20,
            "transaction_mode": "IMMEDIATE",
            "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;",
        },
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

AUTHENTICATION_BACKENDS = [
    "allauth.account.auth_backends.AuthenticationBackend",
]

# Accounts: e-mail + wachtwoord, geen leeftijds- of geboortedatumveld.
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
ACCOUNT_CONFIRM_EMAIL_ON_GET = False
ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS = 3
ACCOUNT_LOGOUT_ON_GET = False
ACCOUNT_EMAIL_SUBJECT_PREFIX = "[typgeit] "
LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

SESSION_COOKIE_AGE = 60 * 60 * 24 * 14
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

# E-mail: console in ontwikkeling, SMTP zodra TYPGEIT_EMAIL_HOST is gezet. Certificaten worden
# altijd gecontroleerd (geen ssl_certfile/keyfile-uitzonderingen).
EMAIL_HOST = os.environ.get("TYPGEIT_EMAIL_HOST", "")
if EMAIL_HOST:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
elif DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
else:
    EMAIL_BACKEND = "apps.course.mail.UnconfiguredEmailBackend"
EMAIL_PORT = int(os.environ.get("TYPGEIT_EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("TYPGEIT_EMAIL_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("TYPGEIT_EMAIL_PASSWORD", "")
EMAIL_USE_SSL = env_bool("TYPGEIT_EMAIL_SSL", False)
EMAIL_USE_TLS = env_bool("TYPGEIT_EMAIL_STARTTLS", not EMAIL_USE_SSL)
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = os.environ.get("TYPGEIT_FROM_EMAIL", EMAIL_HOST_USER or "typgeit@localhost")
SERVER_EMAIL = DEFAULT_FROM_EMAIL

LANGUAGE_CODE = "nl"
TIME_ZONE = "Europe/Amsterdam"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = Path(os.environ.get("TYPGEIT_STATIC_ROOT", BASE_DIR / "staticfiles"))
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

# Productie: HTTPS wordt door een reverse proxy beëindigd.
HTTPS_ENABLED = not DEBUG and env_bool("TYPGEIT_HTTPS", True)
# Subdomein- en preload-HSTS zijn bewust niet aan voor dit prototype.
SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]
if not DEBUG:
    if HTTPS_ENABLED:
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
        SECURE_SSL_REDIRECT = env_bool("TYPGEIT_SSL_REDIRECT", False)
        # Gezondheidscontroles van de proxy of monitoring sturen vaak geen X-Forwarded-Proto.
        SECURE_REDIRECT_EXEMPT = [r"^healthz$"]
        SESSION_COOKIE_SECURE = True
        CSRF_COOKIE_SECURE = True
        SECURE_HSTS_SECONDS = int(os.environ.get("TYPGEIT_HSTS_SECONDS", "0"))
    USE_X_FORWARDED_HOST = env_bool("TYPGEIT_USE_X_FORWARDED_HOST", False)
    SECURE_REFERRER_POLICY = "same-origin"

X_FRAME_OPTIONS = "DENY"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": os.environ.get("TYPGEIT_LOG_LEVEL", "INFO")},
}
