from ttkbootstrap import Button, Frame, Treeview, Scrollbar, VERTICAL, Combobox
from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from CommonLayer.dto.user_dto import UserDTO
from CommonLayer.enums.user_role import UserRole
from CommonLayer.enums.task_status import TaskStatus
from PresentationLayer.components.add_edit_task_view import AddEditTaskView
from PresentationLayer.views.task_details_view import TaskDetailsView
from PresentationLayer.components.tooltip import ToolTip
from tkinter import messagebox


class TaskManagementView(Frame):
    def __init__(self, master, main_view, user: UserDTO, user_service: UserService, task_service: TaskService):
        super().__init__(master)
        self.main_view = main_view
        self.user = user
        self.user_service = user_service
        self.task_service = task_service
        self.current_tasks = []

        self._configure_layout()
        self._initialize_buttons()
        self._setup_treeview()
        self._load_tasks()

    # ---------- Layout ----------
    def _configure_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # ---------- Widgets ----------
    def _initialize_buttons(self):
        self.buttons_frame = Frame(self)
        self.buttons_frame.grid(row=2, column=0, padx=10, pady=(10, 0), sticky='w')

        self.back_btn = Button(
            self.buttons_frame,
            text="Back",
            bootstyle="danger",
            command=self._back_to_home
        )
        self.back_btn.pack(side="left", padx=(0, 10), pady=(0, 10))

        # ---------- Manager buttons ----------
        if self.user.role == UserRole.MANAGER:
            self.add_btn = Button(self.buttons_frame, text="Add Task", bootstyle="success", command=self._add_task)
            self.add_btn.pack(side="left", padx=(0, 10), pady=(0, 10))

            self.edit_btn = Button(self.buttons_frame, text="Edit Task", bootstyle="primary", command=self._edit_task)
            self.edit_btn.pack(side="left", padx=(0, 10), pady=(0, 10))

            self.delete_btn = Button(self.buttons_frame, text="Delete Task", bootstyle="danger", command=self._delete_task)
            self.delete_btn.pack(side="left", padx=(0, 10), pady=(0, 10))

        # ---------- Promote button ----------
        self.promote_status_btn = Button(
            self.buttons_frame,
            text="Select a task",
            bootstyle="info",
            command=self._update_task_status
        )
        self.promote_status_btn.pack(side="left", pady=(0, 10))

    # ---------- ComboBox ----------
    def _setup_combo_boxes(self):
        values = [TaskStatus.TODO.value.replace("_", " ").title(),
                  TaskStatus.IN_PROGRESS.value.replace("_", " ").title(),
                  TaskStatus.REQUEST_DONE.value.replace("_", " ").title(),
                  TaskStatus.DONE.value.replace("_", " ").title()]
        self.status_combo = Combobox(
            self,
            values=values,

        )
    # ---------- Treeview ----------
    def _setup_treeview(self):
        columns = ("Title", "Status", "Priority", "Username") if self.user.role == UserRole.MANAGER else ("Title", "Status", "Priority")
        self.task_table = Treeview(self, columns=columns, show="headings", height=15, bootstyle="info")
        for col in columns:
            self.task_table.heading(col, text=col)
            self.task_table.column(col, width=150 if col == "Title" else 100, anchor="center")
        self.task_table.grid(row=1, column=0, padx=(10, 0), sticky="nsew")

        scrollbar = Scrollbar(self, orient=VERTICAL, command=self.task_table.yview, bootstyle="info")
        self.task_table.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, padx=(0, 10), sticky="ns")

        ToolTip(self.task_table, "برای دیدن جزئیات روی تسک دابل کلیک کنید")
        self.task_table.bind("<Double-1>", self._on_task_double_click)
        self.task_table.bind("<<TreeviewSelect>>", self._on_task_select)

    def _on_task_double_click(self, event):
        task = self._get_selected_task()
        if task:
            TaskDetailsView(self, task, self.user, self.task_service)

    # ---------- Data Loading ----------
    def _load_tasks(self):
        self.task_table.delete(*self.task_table.get_children())
        response = self.task_service.get_tasks(current_user=self.user) if self.user.role != UserRole.DEFAULT_USER else self.task_service.get_task_by_user_id(self.user.id)

        if not response.success:
            messagebox.showerror("Error", response.message)
            self.current_tasks = []
            return

        self.current_tasks = response.data or []

        for task in self.current_tasks:
            # تبدیل وضعیت به Enum (اگه string باشه)
            if isinstance(task.status, str):
                try:
                    task.status = TaskStatus(task.status)
                except ValueError:
                    print(f"⚠ Unknown status from DB: {task.status}")

            status_label = getattr(task.status, "value", str(task.status)).replace("_", " ").title()
            priority = task.priority
            priority_label = getattr(priority, "value", str(priority)).replace("_", " ").title()\
                if not isinstance(priority, tuple) else str(priority[0]).replace("_", " ").title()

            if self.user.role == UserRole.MANAGER:
                username = getattr(task, "user_username", str(getattr(task, "user_id", "Unknown")))
                self.task_table.insert("", "end", values=(task.title, status_label, priority_label, username))
            else:
                self.task_table.insert("", "end", values=(task.title, status_label, priority_label))

    def _get_selected_task(self):
        selected = self.task_table.selection()
        if not selected:
            return None
        index = self.task_table.index(selected[0])
        if index < 0 or index >= len(self.current_tasks):
            return None
        task = self.current_tasks[index]

        # تبدیل به Enum برای اطمینان
        if isinstance(task.status, str):
            try:
                task.status = TaskStatus(task.status)
            except ValueError:
                print(f"⚠ Unknown status: {task.status}")

        return task

    # ---------- Actions ----------
    def _add_task(self):
        AddEditTaskView(
            self,
            self.user_service,
            self.task_service,
            current_user=self.user,
            mode="add",
            callback=self._load_tasks
        )

    def _edit_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        AddEditTaskView(
            self,
            self.user_service,
            self.task_service,
            current_user=self.user,
            mode="edit",
            task=task,
            callback=self._load_tasks
        )

    def _delete_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        if not messagebox.askyesno("Confirm", f"Delete task '{task.title}'?"):
            return
        resp = self.task_service.delete_task(task.id, current_user=self.user)
        if resp.success:
            messagebox.showinfo("Deleted", "Task deleted successfully.")
            self._load_tasks()
        else:
            messagebox.showerror("Error", resp.message or "Failed to delete task.")

    def _on_task_select(self, event):
        """وقتی کاربر تسکی انتخاب می‌کنه متن دکمه رو آپدیت کنه"""
        task = self._get_selected_task()
        if not task:
            self.promote_status_btn.config(text="Select a task")
            return

        if self.user.role == UserRole.DEFAULT_USER:
            if task.status == TaskStatus.TODO:
                self.promote_status_btn.config(text="Mark as In Progress")
            elif task.status == TaskStatus.IN_PROGRESS:
                self.promote_status_btn.config(text="Request to Done")
            else:
                self.promote_status_btn.config(text="No Further Action")
        elif self.user.role == UserRole.MANAGER:
            if task.status == TaskStatus.TODO:
                self.promote_status_btn.config(text="Mark as In Progress")
            elif task.status == TaskStatus.REQUEST_DONE:
                self.promote_status_btn.config(text="Approve as Done")
            else:
                self.promote_status_btn.config(text="No Further Action")

    def _update_task_status(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return

        next_status = None

        # ---- قوانین برای DefaultUser ----
        if self.user.role == UserRole.DEFAULT_USER:
            if task.status == TaskStatus.TODO:
                next_status = TaskStatus.IN_PROGRESS
            elif task.status == TaskStatus.IN_PROGRESS:
                next_status = TaskStatus.REQUEST_DONE
            else:
                messagebox.showwarning("Warning", "You cannot promote this task further.")
                return

        # ---- قوانین برای Manager ----
        elif self.user.role == UserRole.MANAGER:
            if task.status == TaskStatus.TODO:
                next_status = TaskStatus.IN_PROGRESS
            elif task.status == TaskStatus.REQUEST_DONE:
                next_status = TaskStatus.DONE
            else:
                messagebox.showinfo("Info", "Task is already done.")
                return

        # درخواست به سرویس
        resp = self.task_service.update_task(
            task_id=task.id,
            current_user=self.user,
            new_status=next_status
        )

        if resp.success:
            messagebox.showinfo("Success", f"Task promoted to {next_status.value.replace('_', ' ').title()}.")
            self._load_tasks()
        else:
            messagebox.showerror("Error", resp.message or "Failed to promote task.")

    def _back_to_home(self):
        self.main_view.switch_frame("home", self.user)