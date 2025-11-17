from django.apps import AppConfig
from django.conf import settings


class ListingsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.listings"

    def ready(self):
        # Optionally ensure S3 bucket exists on startup
        # Set AUTO_CREATE_S3_BUCKET=False in settings to disable
        if getattr(settings, "AUTO_CREATE_S3_BUCKET", True):
            try:
                from .utils import ensure_s3_bucket_exists

                ensure_s3_bucket_exists()
            except Exception:
                # Fail silently during startup - bucket creation can be done manually
                pass
