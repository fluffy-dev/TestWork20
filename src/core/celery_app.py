from celery import Celery
from src.core.config import redis_settings

celery_app = Celery(
    "tasks",
    broker=redis_settings.url,
    backend=redis_settings.url,
    include=["src.quotes.tasks"]
)

celery_app.conf.update(
    task_track_started=True,
)