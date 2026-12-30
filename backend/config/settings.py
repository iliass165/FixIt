import environ
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BASE_DIR.parent

env = environ.Env(
    DEBUG=(bool, False),
)
environ.Env.read_env(PROJECT_DIR / ".env")

SECRET_KEY = env("DJANGO_SECRET_KEY", default="django-insecure-fixit-dev-key-change-me")
DEBUG = env.bool("DJANGO_DEBUG", default=True)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "drf_spectacular",
    "accounts",
    "catalog",
    "professionals",
    "bookings",
    "payments",
    "reviews",
    "chat",
    "recommendations",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "mssql",
        "NAME": env("MSSQL_DATABASE", default="FixIt"),
        "USER": env("MSSQL_USER", default="fixit_app"),
        "PASSWORD": env("MSSQL_PASSWORD", default=""),
        "HOST": env("MSSQL_HOST", default="127.0.0.1"),
        "PORT": env("MSSQL_PORT", default="1433"),
        "OPTIONS": {
            "driver": env("MSSQL_DRIVER", default="ODBC Driver 18 for SQL Server"),
            "extra_params": env(
                "MSSQL_EXTRA_PARAMS",
                default="Encrypt=no;TrustServerCertificate=yes;",
            ),
        },
    }
}

# SQL Server is the business database created by schema.sql.
# FixIt app models are managed=False; the API uses its own Utilisateur table
# (passwords hashed with Django) instead of django.contrib.auth.
# No extra Django tables are created: fixit_app cannot CREATE TABLE.
MIGRATION_MODULES = {
    "auth": None,
    "contenttypes": None,
    "accounts": None,
    "catalog": None,
    "professionals": None,
    "bookings": None,
    "payments": None,
    "reviews": None,
    "chat": None,
    "recommendations": None,
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "accounts.authentication.FixItJWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=12),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "FixIt API",
    "DESCRIPTION": "API FixIt - SQL Server + MongoDB + Neo4j",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SECURITY": [{"BearerAuth": []}],
    "COMPONENTS": {
        "securitySchemes": {
            "BearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT",
            }
        }
    },
}

CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=True)
CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=["http://localhost:8000", "http://127.0.0.1:8000"],
)

MONGO_URI = env(
    "MONGO_URI",
    default=(
        "mongodb://riham:AppFix2026!@127.0.0.1:27017,127.0.0.1:27018,"
        "127.0.0.1:27019/fixit?replicaSet=rs0&authSource=admin"
    ),
)
# Hosts directs (Windows) : les noms mongo1/2/3 du Replica Set ne se resolvent
# pas sur l'hote. Laisser vide pour utiliser MONGO_URI.
MONGO_HOSTS = env.list("MONGO_HOSTS", default=[])
MONGO_DIRECT_URI = env(
    "MONGO_DIRECT_URI",
    default=(
        "mongodb://riham:AppFix2026!@127.0.0.1:27017/fixit"
        "?directConnection=true&authSource=admin"
    ),
)
MONGO_DB = env("MONGO_DB", default="fixit")

NEO4J_URI = env("NEO4J_URI", default="bolt://127.0.0.1:7687")
NEO4J_USER = env("NEO4J_USER", default="fixit_writer_appli")
NEO4J_PASSWORD = env("NEO4J_PASSWORD", default="")

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Casablanca"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
