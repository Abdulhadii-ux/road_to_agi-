from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = "dev-key-for-a-student-project"
DEBUG = True
ALLOWED_HOSTS = ["*"]
INSTALLED_APPS = ["tracker"]
MIDDLEWARE = []
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
              "APP_DIRS": True, "OPTIONS": {"context_processors": []}}]
DATABASES = {}          # no database needed: the data comes from CSV files
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
