from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from DataAccessLayer.models.base import Base

# مسیر دیتابیس SQLite (می‌تونی بعداً PostgreSQL یا MySQL بذاری)
DATABASE_URL = "sqlite:///task_management.db"

# Engine اصلی
engine = create_engine(DATABASE_URL, echo=True, future=True)

# SessionLocal برای هر transaction
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

# تابع ساخت همه جداول
def init_db():
    from DataAccessLayer.models.user import User
    from DataAccessLayer.models.task import Task
    from DataAccessLayer.models.performance_log import PerformanceLog
    Base.metadata.create_all(bind=engine)