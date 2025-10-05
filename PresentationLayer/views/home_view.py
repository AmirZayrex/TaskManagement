from ttkbootstrap import Button, Label, Frame
from CommonLayer.dto.user_dto import UserDTO
from BusinessLogicLayer.services.user_service import UserService
from CommonLayer.enums.user_role import UserRole


class HomeView(Frame):
    def __init__(self, master, main_view, user_service: UserService, current_user: UserDTO):
        super().__init__(master)
        self.master = master
        self.main_view = main_view
        self.user_service = user_service
        self.current_user = current_user

        self._configure_layout()
        self._initialize_widgets()
        self._initialize_buttons()

    # ---------- Layout ----------
    def _configure_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # ---------- Widgets ----------
    def _initialize_widgets(self):
        # Container مشابه LoginView
        self.form_frame = Frame(self, padding=30, bootstyle="light")
        self.form_frame.grid(row=0, column=0, padx=50, pady=50)

        role_name = getattr(self.current_user.role, "name", str(self.current_user.role))

        self.welcome_label = Label(
            self.form_frame,
            text=f"Welcome {self.current_user.full_name} ({role_name})",

            font=("Helvetica", 18, "bold"),
            bootstyle="primary"
        )
        self.welcome_label.grid(row=0, column=0, pady=(0, 20))

    # ---------- Buttons ----------
    def _initialize_buttons(self):
        row = 1

        # Task Management Button
        self.task_btn = Button(
            self.form_frame,
            text=f"📊 {'Task Management' if self.current_user.role == UserRole.MANAGER else 'My Tasks'}",
            bootstyle="info",
            command=self._go_to_task_management,
            width=20,
            padding=(10, 8)
        )
        self.task_btn.grid(row=row, column=0, pady=10)
        row += 1

        # User Overview Button
        if self.current_user.role == UserRole.MANAGER:
            self.user_btn = Button(
                self.form_frame,
                text="🧑‍💻 User Overview",
                bootstyle="secondary",
                command=self._go_to_user_overview,
                width=20,
                padding=(10, 8)
            )
            self.user_btn.grid(row=row, column=0, pady=10)
            row += 1

            # Pending Approvals Button
            self.pending_tasks_btn = Button(
                self.form_frame,
                text="📝 Pending Approvals",
                bootstyle="primary",
                command=self._go_to_to_pending_tasks,
                width=20,
                padding=(10, 8)
            )
            self.pending_tasks_btn.grid(row=row, column=0, pady=10)
            row += 1

        # Logout Button
        self.logout_btn = Button(
            self.form_frame,
            text="Logout",
            bootstyle="danger",
            command=self._logout,
            width=20,
            padding=(10, 8)
        )
        self.logout_btn.grid(row=row, column=0, pady=10)

    # ---------- Actions ----------
    def _go_to_task_management(self):
        self.main_view.switch_frame("task_management", user=self.current_user)

    def _go_to_user_overview(self):
        # بعداً فعال می‌کنیم
        # from PresentationLayer.views.user_overview_view import UserOverviewView
        # UserOverviewView(self, self.user_service)
        pass

    def _go_to_to_pending_tasks(self):
        pass

    def _logout(self):
        self.main_view.switch_frame("login")