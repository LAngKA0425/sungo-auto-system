import os

# Required — crash at import time if missing, don't silently produce broken behavior
TELEGRAM_BOT_TOKEN: str = os.environ["TELEGRAM_BOT_TOKEN"]

REDIS_URL: str = os.environ.get("REDIS_URL", "redis://redis:6379/0")

# Set by docker-compose environment block; also used by google-cloud-vision SDK
GOOGLE_APPLICATION_CREDENTIALS: str = os.environ.get(
    "GOOGLE_APPLICATION_CREDENTIALS", "/app/.secrets/gcp-vision-sa.json"
)
