"""Paramètres de développement local et d'essai (Docker Compose inclus)."""
from .base import *  # noqa: F401,F403
from .base import ALLOWED_HOSTS, SECRET_KEY

DEBUG = True

SECRET_KEY = SECRET_KEY or "dev-only-insecure-key-do-not-use-in-production"
ALLOWED_HOSTS = ALLOWED_HOSTS or ["localhost", "127.0.0.1", "[::1]", "0.0.0.0"]

# Les e-mails éventuels s'affichent dans la console
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
