from arq.connections import RedisSettings
from arq.cron import cron

from ...core.config import settings
from .functions import (
    sample_background_task,
    shutdown,
    startup,
    sync_thinkific_courses,
    sync_thinkific_enrollments,
    sync_thinkific_users,
)

REDIS_QUEUE_HOST = settings.REDIS_QUEUE_HOST
REDIS_QUEUE_PORT = settings.REDIS_QUEUE_PORT


class WorkerSettings:
    functions = [
        sample_background_task,
        sync_thinkific_users,
        sync_thinkific_courses,
        sync_thinkific_enrollments,
    ]
    
    # Schedule Thinkific sync tasks if enabled
    cron_jobs = []
    if settings.THINKIFIC_SYNC_ENABLED and settings.THINKIFIC_SYNC_INTERVAL_MINUTES:
        # Convert minutes to cron expression (run every X minutes)
        interval = settings.THINKIFIC_SYNC_INTERVAL_MINUTES
        cron_jobs = [
            cron(sync_thinkific_users, minute={i for i in range(0, 60, interval)}, run_at_startup=True),
            cron(sync_thinkific_courses, minute={i for i in range(5, 60, interval)}, run_at_startup=False),
            cron(sync_thinkific_enrollments, minute={i for i in range(10, 60, interval)}, run_at_startup=False),
        ]
    
    redis_settings = RedisSettings(host=REDIS_QUEUE_HOST, port=REDIS_QUEUE_PORT)
    on_startup = startup
    on_shutdown = shutdown
    handle_signals = False
