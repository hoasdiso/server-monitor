from datetime import datetime, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.database import AsyncSessionLocal
from app.models.metric import SystemMetric
from app.services import collector
from app.services import alert_service

scheduler = AsyncIOScheduler()


async def collect_and_save() -> None:
    data = collector.collect_metrics()
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    async with AsyncSessionLocal() as db:
        try:
            metric = SystemMetric(collected_at=now, **data)
            db.add(metric)
            await db.flush()
            await alert_service.check_thresholds(db, data)
            await db.commit()
        except Exception:
            await db.rollback()
            raise


def start_scheduler(interval_seconds: int) -> None:
    scheduler.add_job(collect_and_save, "interval", seconds=interval_seconds, id="collect")
    scheduler.start()


def stop_scheduler() -> None:
    scheduler.shutdown(wait=False)
