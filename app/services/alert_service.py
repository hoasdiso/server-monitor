from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import Alert, AlertStatus, MetricType, Severity
from app.config import settings


_RULES = [
    (MetricType.cpu, Severity.critical, lambda s: s.CPU_CRIT_THRESHOLD, "cpu_percent", "CPU"),
    (MetricType.cpu, Severity.warning, lambda s: s.CPU_WARN_THRESHOLD, "cpu_percent", "CPU"),
    (MetricType.memory, Severity.critical, lambda s: s.MEM_CRIT_THRESHOLD, "mem_percent", "内存"),
    (MetricType.memory, Severity.warning, lambda s: s.MEM_WARN_THRESHOLD, "mem_percent", "内存"),
    (MetricType.disk, Severity.critical, lambda s: s.DISK_CRIT_THRESHOLD, "disk_percent", "磁盘"),
    (MetricType.disk, Severity.warning, lambda s: s.DISK_WARN_THRESHOLD, "disk_percent", "磁盘"),
]

_LEVEL_NAMES = {Severity.critical: "严重", Severity.warning: "警告"}


async def check_thresholds(db: AsyncSession, metric_data: dict) -> None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    for metric_type, severity, threshold_fn, field, label in _RULES:
        threshold = threshold_fn(settings)
        value = metric_data[field]

        result = await db.execute(
            select(Alert).where(
                Alert.metric_type == metric_type,
                Alert.severity == severity,
                Alert.status == AlertStatus.triggered,
            )
        )
        open_alert = result.scalar_one_or_none()

        if value >= threshold:
            if open_alert is None:
                level_name = _LEVEL_NAMES[severity]
                msg = f"{label} 使用率 {value:.1f}% 超过{level_name}阈值 {threshold}%"
                db.add(Alert(
                    metric_type=metric_type,
                    severity=severity,
                    threshold=threshold,
                    current_value=value,
                    message=msg,
                    status=AlertStatus.triggered,
                    triggered_at=now,
                ))
        else:
            if open_alert is not None:
                open_alert.status = AlertStatus.resolved
                open_alert.resolved_at = now

    await db.flush()
