from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Float, DateTime
from .base import Base
from datetime import datetime

class PerformanceLog(Base):
    __tablename__ = "performance_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    method_name: Mapped[str] = mapped_column(String(255), nullable=False)
    elapsed_time_ms: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)