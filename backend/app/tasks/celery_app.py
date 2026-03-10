from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "sps_bi",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="America/Guayaquil",
    enable_utc=True,
    worker_concurrency=4,
    worker_prefetch_multiplier=2,
)

celery_app.conf.beat_schedule = {}
