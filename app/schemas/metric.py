from pydantic import BaseModel
from datetime import datetime


class MetricRead(BaseModel):
    id: int
    collected_at: datetime
    cpu_percent: float
    mem_total: int
    mem_used: int
    mem_percent: float
    disk_total: int
    disk_used: int
    disk_percent: float
    net_bytes_sent: int
    net_bytes_recv: int
    net_sent_speed: float
    net_recv_speed: float

    model_config = {"from_attributes": True}


class MetricSummary(BaseModel):
    avg_cpu: float
    max_cpu: float
    avg_mem: float
    max_mem: float
    avg_disk: float
    max_disk: float
    count: int
