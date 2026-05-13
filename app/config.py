from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+aiomysql://root:password@localhost:3306/monitor_db"
    COLLECT_INTERVAL: int = 30

    CPU_WARN_THRESHOLD: float = 70.0
    CPU_CRIT_THRESHOLD: float = 90.0
    MEM_WARN_THRESHOLD: float = 80.0
    MEM_CRIT_THRESHOLD: float = 95.0
    DISK_WARN_THRESHOLD: float = 85.0
    DISK_CRIT_THRESHOLD: float = 95.0

    DEBUG: bool = False

    class Config:
        env_file = ".env"


settings = Settings()
