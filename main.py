from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from PresentationLayer.views.main_view import MainView

def main():
    task_service = TaskService(None)  # ریپوی واقعی یا فیکتوری تست
    user_service = UserService(None)

    app = MainView(task_service, user_service)
    app.master.mainloop()

if __name__ == "__main__":
    main()