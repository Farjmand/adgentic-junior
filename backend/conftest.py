import django
from django.conf import settings


def pytest_configure():
    settings.configure(
        INSTALLED_APPS=[
            "corsheaders",
            "django.contrib.contenttypes",
            "django.contrib.staticfiles",
            "campaigns",
        ],
        MIDDLEWARE=[
            "corsheaders.middleware.CorsMiddleware",
            "django.middleware.common.CommonMiddleware",
        ],
        ROOT_URLCONF="adgentic.urls",
        DATABASES={},
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": [],
                "APP_DIRS": True,
                "OPTIONS": {"context_processors": ["django.template.context_processors.request"]},
            }
        ],
        CORS_ALLOWED_ORIGINS=["http://localhost:5173"],
        SECRET_KEY="test-secret-key",
    )
