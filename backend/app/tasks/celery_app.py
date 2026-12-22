from celery import Celery
from app.config import get_settings
settings = get_settings()
celery_app = Celery("playearn", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"])

@celery_app.task
def sync_offerwall_tasks():
    """Periodic sync placeholder — real sync via /tasks/sync endpoint."""
    return "ok"
