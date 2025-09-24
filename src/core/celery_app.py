from celery import Celery
from src.core.redis import settings as redis_settings

celery_app = Celery(
    "tasks",
    broker=redis_settings.url,
    backend=redis_settings.url,
    include=["src.quotes.tasks"]
)

celery_app.conf.update(
    task_track_started=True,
)