from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from PresentationLayer.views.task_management_view import TaskManagementView
from PresentationLayer.views.login_view import LoginView


class MainView:
    def __init__(self, master, task_service: TaskService, user_service: UserService):
        self.master = master
        self.task_service = task_service
        self.user_service = user_service
        self.frames = {}

        # Login frame
        login_frame = LoginView(master, self, self.user_service)
        self.add_frame("login", login_frame)

        # فریم Home را هنوز نساخته‌ایم، بعد از لاگین ساخته می‌شود
        self.frames["home"] = None

        # نمایش فقط login
        self.switch_frame("login")

    def add_frame(self, name, frame):
        self.frames[name] = frame
        frame.grid(row=0, column=0, sticky="nsew")
        frame.grid_remove()  # hide initially

    def switch_frame(self, name, user=None):
        for f in self.frames.values():
            if f:
                f.grid_remove()

        # اگر فریم Home هنوز ساخته نشده و کاربر واقعی موجود است، بساز
        if name == "home" and self.frames["home"] is None and user:
            home_frame = TaskManagementView(self.master,
                                            self, user=user,
                                            user_service=self.user_service,
                                            task_service=self.task_service,
                                             )
            self.add_frame("home", home_frame)

        frame = self.frames[name]
        if user and hasattr(frame, "user"):
            frame.user = user
            if hasattr(frame, "_load_tasks"):
                frame._load_tasks()

        frame.grid()
        frame.tkraise()
        return frame