from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone
from app.database import get_db
from app.models.alert import Alert, AlertStatus
from app.schemas.alert import AlertRead

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertRead])
async def list_alerts(
    status: str | None = Query(default=None, description="triggered / resolved"),
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    q = select(Alert).order_by(desc(Alert.triggered_at)).limit(limit)
    if status:
        try:
            q = q.where(Alert.status == AlertStatus(status))
        except ValueError:
            raise HTTPException(status_code=400, detail="status 只能是 triggered 或 resolved")
    result = await db.execute(q)
    return result.scalars().all()


@router.post("/{alert_id}/resolve", response_model=AlertRead)
async def resolve_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if alert is None:
        raise HTTPException(status_code=404, detail="告警不存在")
    if alert.status == AlertStatus.resolved:
        raise HTTPException(status_code=400, detail="告警已恢复，无需重复操作")
    alert.status = AlertStatus.resolved
    alert.resolved_at = datetime.now(timezone.utc).replace(tzinfo=None)
    return alert
