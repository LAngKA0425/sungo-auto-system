from celery import Celery
from app.config import REDIS_URL

celery = Celery("sungo", broker=REDIS_URL, backend=REDIS_URL)

celery.conf.task_default_queue = "default"
celery.conf.task_serializer = "json"
celery.conf.result_serializer = "json"
celery.conf.accept_content = ["json"]

# Auto-discover app/tasks.py so task decorators are registered
celery.autodiscover_tasks(["app"])
