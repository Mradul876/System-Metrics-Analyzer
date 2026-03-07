"""
APScheduler periodic maintenance tasks.
"""

import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from .config import CLEANUP_DAYS
from .models import MetricSnapshot, Recommendation

logger = logging.getLogger(__name__)

_scheduler: BackgroundScheduler | None = None


def _cleanup_old_data(session_factory) -> None:
    """Delete metric snapshots and resolved recommendations older than CLEANUP_DAYS."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=CLEANUP_DAYS)
    with session_factory() as session:
        deleted_snapshots = (
            session.query(MetricSnapshot)
            .filter(MetricSnapshot.timestamp < cutoff)
            .delete(synchronize_session=False)
        )
        deleted_recs = (
            session.query(Recommendation)
            .filter(Recommendation.timestamp < cutoff, Recommendation.resolved.is_(True))
            .delete(synchronize_session=False)
        )
        session.commit()
        logger.info(
            "Cleanup: removed %d snapshots and %d resolved recommendations older than %d days.",
            deleted_snapshots,
            deleted_recs,
            CLEANUP_DAYS,
        )


def start_scheduler(session_factory) -> BackgroundScheduler:
    global _scheduler
    _scheduler = BackgroundScheduler(timezone="UTC")
    _scheduler.add_job(
        _cleanup_old_data,
        "interval",
        hours=24,
        args=[session_factory],
        id="cleanup_old_data",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info("APScheduler started — cleanup job runs every 24 hours.")
    return _scheduler


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("APScheduler stopped.")
