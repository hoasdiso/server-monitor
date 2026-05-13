from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone, timedelta
from app.database import get_db
from app.models.metric import SystemMetric
from app.schemas.metric import MetricRead, MetricSummary

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("/latest", response_model=MetricRead)
async def get_latest(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(SystemMetric).order_by(desc(SystemMetric.collected_at)).limit(1)
    )
    metric = result.scalar_one_or_none()
    if metric is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="暂无数据")
    return metric


@router.get("/history", response_model=list[MetricRead])
async def get_history(
    minutes: int = Query(default=60, ge=1, le=1440),
    db: AsyncSession = Depends(get_db),
):
    since = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=minutes)
    result = await db.execute(
        select(SystemMetric)
        .where(SystemMetric.collected_at >= since)
        .order_by(SystemMetric.collected_at)
    )
    return result.scalars().all()


@router.get("/summary", response_model=MetricSummary)
async def get_summary(
    minutes: int = Query(default=60, ge=1, le=1440),
    db: AsyncSession = Depends(get_db),
):
    since = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=minutes)
    result = await db.execute(
        select(
            func.avg(SystemMetric.cpu_percent),
            func.max(SystemMetric.cpu_percent),
            func.avg(SystemMetric.mem_percent),
            func.max(SystemMetric.mem_percent),
            func.avg(SystemMetric.disk_percent),
            func.max(SystemMetric.disk_percent),
            func.count(SystemMetric.id),
        ).where(SystemMetric.collected_at >= since)
    )
    row = result.one()
    return MetricSummary(
        avg_cpu=round(row[0] or 0, 2),
        max_cpu=round(row[1] or 0, 2),
        avg_mem=round(row[2] or 0, 2),
        max_mem=round(row[3] or 0, 2),
        avg_disk=round(row[4] or 0, 2),
        max_disk=round(row[5] or 0, 2),
        count=row[6] or 0,
    )
