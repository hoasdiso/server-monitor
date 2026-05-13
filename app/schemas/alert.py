from pydantic import BaseModel
from datetime import datetime
from app.models.alert import MetricType, Severity, AlertStatus


class AlertRead(BaseModel):
    id: int
    metric_type: MetricType
    severity: Severity
    threshold: float
    current_value: float
    message: str
    status: AlertStatus
    triggered_at: datetime
    resolved_at: datetime | None

    model_config = {"from_attributes": True}
