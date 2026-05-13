from sqlalchemy import BigInteger, Float, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from app.database import Base


class SystemMetric(Base):
    __tablename__ = "system_metrics"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    collected_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)

    cpu_percent: Mapped[float] = mapped_column(Float, nullable=False)

    mem_total: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mem_used: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mem_percent: Mapped[float] = mapped_column(Float, nullable=False)

    disk_total: Mapped[int] = mapped_column(BigInteger, nullable=False)
    disk_used: Mapped[int] = mapped_column(BigInteger, nullable=False)
    disk_percent: Mapped[float] = mapped_column(Float, nullable=False)

    net_bytes_sent: Mapped[int] = mapped_column(BigInteger, nullable=False)
    net_bytes_recv: Mapped[int] = mapped_column(BigInteger, nullable=False)
    net_sent_speed: Mapped[float] = mapped_column(Float, nullable=False)
    net_recv_speed: Mapped[float] = mapped_column(Float, nullable=False)
