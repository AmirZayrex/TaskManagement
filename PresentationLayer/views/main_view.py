from PresentationLayer.views.login_view import LoginView
from BusinessLogicLayer.services.user_service import UserService
from BusinessLogicLayer.services.task_service import TaskService
from PresentationLayer.views.master import Master


class MainView:
    def __init__(self, task_service: TaskService, user_service: UserService):
        self.frames = {}
        self.master = Master()
        self.task_service = task_service
        self.user_service = user_service

        # فقط LoginView در شروع
        self.add_frame(
            "login_view",
            LoginView(self.master, self, self.user_service)
        )

        # شروع از صفحه لاگین
        self.switch_frame("login_view")

    def add_frame(self, name, frame):
        self.frames[name] = frame
        frame.grid(row=0, column=0, sticky='nsew')

    def switch_frame(self, name):
        for frame in self.frames.values():
            frame.grid_remove()
        self.frames[name].grid()
        self.frames[name].tkraise()
        return self.frames[name]