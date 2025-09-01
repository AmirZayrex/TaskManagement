from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from CommonLayer.models.base import Base

DATABASE_URL = "sqlite:///task_management.db"

engine = create_engine(DATABASE_URL, echo=True)  # echo=True برای لاگ SQL

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    # import داخل متد برای جلوگیری از circle import
    from DataAccessLayer.models.user import User
    from DataAccessLayer.models.task import Task
    Base.metadata.create_all(bind=engine)