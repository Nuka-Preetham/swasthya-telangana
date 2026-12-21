import logging
from apscheduler.schedulers.background import BackgroundScheduler
from app.config import get_settings
from app.database import SessionLocal
from app.agents.research_agent import research_agent

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler()


def scheduled_refresh_job() -> None:
    logger.info("Starting scheduled autonomous data refresh via Agent 1...")
    db = SessionLocal()
    try:
        summary = research_agent.run_full_refresh(db, compute_embeddings=True)
        logger.info("Scheduled refresh complete: %s", summary)
    except Exception as exc:
        logger.exception("Scheduled refresh failed: %s", exc)
    finally:
        db.close()


def start_scheduler() -> None:
    settings = get_settings()
    if not settings.DATA_REFRESH_ENABLED:
        return
    if not scheduler.running:
        scheduler.add_job(
            scheduled_refresh_job,
            "interval",
            hours=settings.DATA_REFRESH_INTERVAL_HOURS,
            id="autonomous_data_refresh",
            replace_existing=True,
        )
        scheduler.start()
        logger.info(
            "Autonomous Data Refresh scheduler started (interval=%dh).",
            settings.DATA_REFRESH_INTERVAL_HOURS,
        )


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
