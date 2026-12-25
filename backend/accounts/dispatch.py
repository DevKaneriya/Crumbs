"""Queue an email task without ever making the web request wait for the mail server."""
import logging
import threading

from django.conf import settings
from django.db import connections

logger = logging.getLogger(__name__)


def _run(task, args):
    try:
        task.apply(args=args)
    except Exception:
        logger.exception('Email task %s failed', task.name)
    finally:
        connections.close_all()  # this thread opened its own DB connection


def dispatch(task, *args):
    """With a Celery worker: queue it. Without one (eager mode): send on a background thread."""
    try:
        if getattr(settings, 'CELERY_TASK_ALWAYS_EAGER', False):
            threading.Thread(target=_run, args=(task, args)).start()
        else:
            task.delay(*args)
    except Exception:
        logger.exception('Could not queue email task %s', task.name)
