from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from PresentationLayer.views.task_management_view import TaskManagementView
from PresentationLayer.views.login_view import LoginView
from PresentationLayer.views.home_view import HomeView


class MainView:
    def __init__(self, master, task_service: TaskService, user_service: UserService):
        self.master = master
        self.task_service = task_service
        self.user_service = user_service
        self.frames = {}
        self.current_user = None  # کاربر فعلی

        # ساخت LoginView
        login_frame = LoginView(master, self, self.user_service)
        self.add_frame("login", login_frame)

        # نمایش فقط login
        self.switch_frame("login")

    def add_frame(self, name, frame):
        self.frames[name] = frame
        frame.grid(row=0, column=0, sticky="nsew")
        frame.grid_remove()  # hide initially

    def logout(self):
        """خروج کاربر فعلی و برگشت به LoginView"""
        self.current_user = None
        self.switch_frame("login")

    def switch_frame(self, name, user=None):
        """
        سوئیچ بین فریم‌ها و پاس دادن کاربر واقعی
        :param name: نام فریم (login, home, task_management)
        :param user: کاربر فعلی که لاگین کرده
        """
        # مخفی کردن همه فریم‌ها
        for f in self.frames.values():
            if f:
                f.grid_remove()

        # Update current_user فقط وقتی لازم است
        if user is not None:
            self.current_user = user

        # HomeView
        if name == "home":
            # Destroy قدیمی اگر وجود دارد
            if "home" in self.frames and self.frames["home"] is not None:
                self.frames["home"].destroy()
                self.frames["home"] = None

            home_frame = HomeView(
                self.master,
                main_view=self,
                user_service=self.user_service,
                current_user=self.current_user
            )
            self.add_frame("home", home_frame)

        # TaskManagementView
        elif name == "task_management":
            if "task_management" in self.frames and self.frames["task_management"] is not None:
                self.frames["task_management"].destroy()
                self.frames["task_management"] = None

            task_frame = TaskManagementView(
                self.master,
                main_view=self,
                user=self.current_user,
                user_service=self.user_service,
                task_service=self.task_service
            )
            self.add_frame("task_management", task_frame)

        # LoginView
        elif name == "login":
            self.current_user = None
            if "login" not in self.frames or self.frames["login"] is None:
                login_frame = LoginView(self.master, self, self.user_service)
                self.add_frame("login", login_frame)

        # نمایش Frame
        frame = self.frames.get(name)
        if not frame:
            raise ValueError(f"Frame {name} could not be found or created.")

        frame.grid()
        frame.tkraise()
        return frame