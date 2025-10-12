from ttkbootstrap import Frame
from PresentationLayer.components.header import Header
from PresentationLayer.components.sidebar import SideBar


class DashboardView(Frame):
    def __init__(self, master, main_view, user, user_service, task_service):
        super().__init__(master, bootstyle="secondary")  # فریم اصلی خاکستری
        self.main_view = main_view
        self.user = user
        self.user_service = user_service
        self.task_service = task_service

        self._create_layout()

    # ---------- Layout ----------
    def _create_layout(self):
        # Header
        self.header = Header(self, title=f"Welcome, {self.user.username}")
        self.header.pack(fill="x", pady=(0, 10))

        # Content area (sidebar + main content)
        content_frame = Frame(self, bootstyle="secondary")
        content_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        # Sidebar
        self.sidebar = SideBar(content_frame, callback_dict={
            "users": self._open_users,
            "tasks": self._open_tasks,
            "pending": self._open_pending,
            "logout": self._logout
        })
        self.sidebar.pack(side="left", fill="y", padx=(0, 15))

        # Main content frame (سفید)
        self.main_content = Frame(content_frame, bootstyle="light", padding=20)
        self.main_content.pack(side="left", fill="both", expand=True)

    # ---------- Navigation Handlers ----------
    def _open_users(self):
        self._clear_main_content()
        from PresentationLayer.views.user_overview_view import UserOverviewView
        UserOverviewView(self.main_content, self.user_service)

    def _open_tasks(self):
        self._clear_main_content()
        from PresentationLayer.views.task_management_view import TaskManagementView
        TaskManagementView(self.main_content, self.main_view, self.user, self.user_service, self.task_service)

    def _open_pending(self):
        self._clear_main_content()
        # Add Later
        # from PresentationLayer.views.pending_tasks_view import PendingTasksView
        # PendingTasksView(self.main_content, self.task_service)

    def _logout(self):
        self.main_view.switch_frame("login")

    # ---------- Helpers ----------
    def _clear_main_content(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()