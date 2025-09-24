from celery import Celery
from src.core.config import settings

celery_app = Celery(
    "tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["src.quotes.tasks"] # Points Celery to our tasks file
)

celery_app.conf.update(
    task_track_started=True,
)