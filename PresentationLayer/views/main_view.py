from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from PresentationLayer.views.task_management_view import TaskManagementView
from PresentationLayer.views.login_view import LoginView
from PresentationLayer.views.home_view import HomeView
from PresentationLayer.views.dashboard.dashboard_view import DashboardView
from CommonLayer.enums.user_role import UserRole


class MainView:
    def __init__(self, master, task_service: TaskService, user_service: UserService):
        self.master = master
        self.task_service = task_service
        self.user_service = user_service
        self.frames = {}
        self.current_user = None

        # ساخت LoginView
        login_frame = LoginView(master, self, self.user_service)
        self.add_frame("login", login_frame)

        # فقط login نمایش داده شود
        self.switch_frame("login")

    def add_frame(self, name, frame):
        self.frames[name] = frame
        frame.grid(row=0, column=0, sticky="nsew")
        frame.grid_remove()

    def logout(self):
        """خروج کاربر و برگشت به لاگین"""
        self.current_user = None
        self.switch_frame("login")

    def switch_frame(self, name, user=None):
        """تعویض بین صفحه‌ها"""
        # مخفی‌کردن همه فریم‌ها
        for f in self.frames.values():
            if f:
                f.grid_remove()

        # بروزرسانی کاربر فعلی
        if user is not None:
            self.current_user = user

        # ✅ داشبورد یا home بر اساس نقش کاربر
        if name == "home":
            if "home" in self.frames and self.frames["home"] is not None:
                self.frames["home"].destroy()
                self.frames["home"] = None

            # اگر مدیر باشد → DashboardView
            if self.current_user and self.current_user.role == UserRole.MANAGER:
                home_frame = DashboardView(
                    self.master,
                    main_view=self,
                    current_user=self.current_user,
                    user_service=self.user_service,
                    task_service=self.task_service
                )
            else:  # کاربر معمولی → HomeView
                home_frame = HomeView(
                    self.master,
                    main_view=self,
                    user_service=self.user_service,
                    current_user=self.current_user
                )

            self.add_frame("home", home_frame)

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

        elif name == "login":
            self.current_user = None
            if "login" not in self.frames or self.frames["login"] is None:
                login_frame = LoginView(self.master, self, self.user_service)
                self.add_frame("login", login_frame)

        # نمایش فریم انتخاب شده
        frame = self.frames.get(name)
        if not frame:
            raise ValueError(f"Frame {name} not found or failed to create.")

        frame.grid()
        frame.tkraise()
        return frame