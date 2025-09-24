from celery import Celery
from src.core.config import settings

celery_app = Celery(
    "tasks",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["src.quotes.tasks"]
)

celery_app.conf.update(
    task_track_started=True,
)