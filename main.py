# main.py
import tkinter as tk
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from DataAccessLayer.models.user import Base as UserBase, User
from DataAccessLayer.models.task import Base as TaskBase, Task
from DataAccessLayer.repositories.user_repository import UserRepository
from DataAccessLayer.repositories.task_repository import TaskRepository
from BusinessLogicLayer.services.user_service import UserService
from BusinessLogicLayer.services.task_service import TaskService
from PresentationLayer.views.main_view import MainView

DB_URL = "sqlite:////Users/mac/PycharmProjects/PythonProject2/TaskManagement/task_management.db"

def setup_database():
    engine = create_engine(DB_URL, echo=False)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()

    # ایجاد جداول
    UserBase.metadata.create_all(engine)
    TaskBase.metadata.create_all(engine)

    # ریپازیتوری‌ها
    user_repo = UserRepository(session)
    task_repo = TaskRepository(session)

    # افزودن کاربران نمونه
    if not user_repo.get_by_username("admin"):
        admin = User(
            username="admin",
            password="admin123",
            first_name="Admin",
            last_name="User",
            role="MANAGER"
        )
        user_repo.add(admin)

    if not user_repo.get_by_username("user1"):
        default_user = User(
            username="user1",
            password="user123",
            first_name="Normal",
            last_name="User",
            role="DEFAULT_USER"
        )
        user_repo.add(default_user)

    return user_repo, task_repo

def main():
    user_repo, task_repo = setup_database()

    user_service = UserService(user_repo)
    task_service = TaskService(task_repo)

    root = tk.Tk()
    root.title("Task Management App")
    # root.geometry("900x600")

    # فقط MainView بساز و به master بده، نیازی به pack نیست
    MainView(root, task_service, user_service)

    root.mainloop()

if __name__ == "__main__":
    main()