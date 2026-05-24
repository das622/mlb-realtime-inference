from celery import Celery

# In Docker, containers can talk to each other using their service names.
# So instead of "localhost", we just say "redis" because that's what we named it in docker-compose.yml
REDIS_URL = "redis://redis:6379/0"

# This creates the "celery" app the worker is looking for
celery = Celery(
    "mlb_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)

# Basic configuration
celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="America/New_York",
    enable_utc=True,
)