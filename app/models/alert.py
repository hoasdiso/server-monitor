from sqlalchemy import Integer, Float, String, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from enum import Enum
from app.database import Base


class MetricType(str, Enum):
    cpu = "cpu"
    memory = "memory"
    disk = "disk"


class Severity(str, Enum):
    warning = "warning"
    critical = "critical"


class AlertStatus(str, Enum):
    triggered = "triggered"
    resolved = "resolved"


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    metric_type: Mapped[MetricType] = mapped_column(SAEnum(MetricType), nullable=False)
    severity: Mapped[Severity] = mapped_column(SAEnum(Severity), nullable=False)
    threshold: Mapped[float] = mapped_column(Float, nullable=False)
    current_value: Mapped[float] = mapped_column(Float, nullable=False)
    message: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[AlertStatus] = mapped_column(
        SAEnum(AlertStatus), nullable=False, default=AlertStatus.triggered
    )
    triggered_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
