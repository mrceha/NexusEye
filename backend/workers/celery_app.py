# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Celery Application Configuration
"""
from celery import Celery
from backend.config import get_settings

settings = get_settings()

celery_app = Celery(
    "nexuseye",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,       # 1 hour max per task
    task_soft_time_limit=3300,  # Soft limit at 55 min
    worker_concurrency=4,
    worker_prefetch_multiplier=1,
)

celery_app.autodiscover_tasks(["backend.workers"])
