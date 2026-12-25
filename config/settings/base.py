"""Paramètres communs du projet BENI BIO (développement et production)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

try:  # python-dotenv : lecture facultative du fichier .env à la racine
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:  # pragma: no cover
    pass


def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on", "oui"}


def env_list(name, default=""):
    raw = os.environ.get(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


# --- Sécurité ---------------------------------------------------------------
# La clé est exigée en production (voir prod.py) et a une valeur d'essai en dev.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
DEBUG = False
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

# --- Applications -----------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    # Applications BENI BIO
    "apps.catalog",
    "apps.cart",
    "apps.promotions",
    "apps.shipping",
    "apps.orders",
    "apps.backoffice",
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
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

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
                "apps.cart.context_processors.shop_and_cart",
            ],
        },
    },
]

# --- Base de données ----------------------------------------------------------
# MySQL 8 par défaut. DB_ENGINE=sqlite permet des essais rapides sans MySQL.
DB_ENGINE = os.environ.get("DB_ENGINE", "mysql").strip().lower()

if DB_ENGINE == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.environ.get("DB_NAME", "beni_bio"),
            "USER": os.environ.get("DB_USER", "beni_bio"),
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
            "PORT": os.environ.get("DB_PORT", "3306"),
            "CONN_MAX_AGE": 60,
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
            "TEST": {
                "CHARSET": "utf8mb4",
                "COLLATION": "utf8mb4_unicode_ci",
            },
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Authentification (espace d'administration : 2 comptes is_staff=True) ---
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LOGIN_URL = "/gestion/connexion/"
LOGIN_REDIRECT_URL = "/gestion/"
LOGOUT_REDIRECT_URL = "/"

# --- Langue et fuseau horaire --------------------------------------------------
LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Abidjan"
USE_I18N = True
USE_TZ = True

# --- Fichiers statiques et médias ---------------------------------------------
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
# Quand DEBUG est False, Django ne sert les images envoyées que si ce réglage est vrai
SERVE_MEDIA = env_bool("DJANGO_SERVE_MEDIA", False)

# --- Informations de la boutique (utilisées par les templates) ----------------
SHOP_NAME = "BENI BIO"
SHOP_TAGLINE = "100 % naturels • bio • artisanaux"
SHOP_ADDRESS = "Attécoubé, marché face Commissariat 10e, Abidjan"
SHOP_WHATSAPP_DISPLAY = os.environ.get("SHOP_WHATSAPP_DISPLAY", "+225 05 86 41 66 23")
SHOP_WHATSAPP_NUMBER = os.environ.get("SHOP_WHATSAPP_NUMBER", "2250586416623")
SHOP_WHATSAPP_URL = f"https://wa.me/{SHOP_WHATSAPP_NUMBER}"
SHOP_INSTAGRAM_URL = os.environ.get("SHOP_INSTAGRAM_URL", "https://www.instagram.com/o_naturel_225/")
SHOP_TIKTOK_URL = os.environ.get("SHOP_TIKTOK_URL", "https://vt.tiktok.com/ZSpCyBsd2/")
SHOP_FACEBOOK_URL = os.environ.get("SHOP_FACEBOOK_URL", "https://www.facebook.com/share/1Q1fBw7FZk/")

# --- Journaux --------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": os.environ.get("DJANGO_LOG_LEVEL", "INFO")},
}
