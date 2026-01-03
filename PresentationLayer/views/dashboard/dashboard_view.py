from ttkbootstrap import Frame
from PresentationLayer.views.dashboard.header import Header
from PresentationLayer.views.dashboard.sidebar import SideBar
from PresentationLayer.views.pending_tasks_view import PendingTasksView
from PresentationLayer.views.task_management_view import TaskManagementView
from PresentationLayer.views.user_overview_view import UserOverviewView

class DashboardView(Frame):
    def __init__(self, master, main_view, current_user, user_service, task_service):
        super().__init__(master)
        self.main_view = main_view
        self.current_user = current_user
        self.user_service = user_service
        self.task_service = task_service

        self._configure_layout()
        self._create_header()
        self._create_sidebar()
        self._create_content_area()

        # صفحه پیش‌فرض
        self.show_tasks_view()

    def _configure_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

    def _create_header(self):
        self.header = Header(self, title="Dashboard")

    def _create_sidebar(self):
        callbacks = {
            "users": self.show_users_view,
            "tasks": self.show_tasks_view,
            "pending": self.show_pending_tasks_view,
            "logout": self.logout
        }
        self.sidebar = SideBar(self, callbacks)
        self.sidebar.grid(row=1, column=0, sticky="nswe")

    def _create_content_area(self):
        self.content_frame = Frame(self, style="light")
        self.content_frame.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # ---------- صفحات مختلف ----------
    def show_users_view(self):
        self.clear_content()
        view = UserOverviewView(self.content_frame, self.main_view, self.current_user, self.user_service)
        view.pack(fill="both", expand=True)

    def show_tasks_view(self):
        self.clear_content()
        view = TaskManagementView(self.content_frame, self.main_view, self.current_user, self.user_service, self.task_service)
        view.pack(fill="both", expand=True)

    def show_pending_tasks_view(self):
        self.clear_content()
        view = PendingTasksView(self.content_frame, self.main_view, self.current_user, self.user_service, self.task_service)
        view.pack(fill="both", expand=True)

    def logout(self):
        self.main_view.logout()