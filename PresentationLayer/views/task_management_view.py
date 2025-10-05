from ttkbootstrap import Button, Frame, Treeview, Scrollbar, VERTICAL, Combobox, Label
from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from CommonLayer.dto.user_dto import UserDTO
from CommonLayer.enums.user_role import UserRole
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority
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
        self._setup_combo_boxes()
        self._setup_treeview()
        self._load_tasks()

    # ---------- Layout ----------
    def _configure_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # ---------- Buttons ----------
    def _initialize_buttons(self):
        self.buttons_frame = Frame(self)
        self.buttons_frame.grid(row=2, column=0, padx=10, pady=(10, 0), sticky='w')

        # Back Button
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
        combos_frame = Frame(self)
        combos_frame.grid(row=0, column=0, padx=5, pady=5)

        col = 0

        # ---------- Filter by User (for MANAGER only) ----------
        if self.user.role == UserRole.MANAGER:
            Label(combos_frame, text="User", font=("Helvetica", 16)).grid(row=0, column=col, padx=10, pady=10)
            fetch_resp = self.user_service.get_all_default_users()
            users = fetch_resp.data or []
            self.usernames = [u.username for u in users]
            self.user_combo = Combobox(
                combos_frame,
                values=["All"] + self.usernames,
                state="readonly",
                style="primary",
                width=12
            )
            self.user_combo.current(0)
            self.user_combo.grid(row=1, column=col, padx=10, pady=5)
            self.user_combo.bind("<<ComboboxSelected>>", lambda e: self._load_tasks())
            col += 1

        # ---------- Status Filter ----------
        Label(combos_frame, text="Status", font=("Helvetica", 16)).grid(row=0, column=col, padx=10, pady=10)
        status_values = [
            "All",
            TaskStatus.TODO.value.replace("_", " ").title(),
            TaskStatus.IN_PROGRESS.value.replace("_", " ").title(),
            TaskStatus.REQUEST_DONE.value.replace("_", " ").title(),
            TaskStatus.DONE.value.replace("_", " ").title()
        ]
        self.status_combo = Combobox(
            combos_frame,
            values=status_values,
            state="readonly",
            style="primary",
            width=14
        )
        self.status_combo.current(0)
        self.status_combo.grid(row=1, column=col, padx=10, pady=5)
        self.status_combo.bind("<<ComboboxSelected>>", lambda e: self._load_tasks())
        col += 1

        # ---------- Priority Filter ----------
        Label(combos_frame, text="Priority", font=("Helvetica", 16)).grid(row=0, column=col, padx=10, pady=10)
        priority_values = ["All"] + [p.value.replace("_", " ").title() for p in TaskPriority]
        self.priority_combo = Combobox(
            combos_frame,
            values=priority_values,
            state="readonly",
            style="primary",
            width=12
        )
        self.priority_combo.current(0)
        self.priority_combo.grid(row=1, column=col, padx=10, pady=5)
        self.priority_combo.bind("<<ComboboxSelected>>", lambda e: self._load_tasks())

    # ---------- Treeview ----------
    def _setup_treeview(self):
        treeview_frame = Frame(self)
        treeview_frame.grid(row=1, column=0, padx=0, pady=5)

        columns = ("Title", "Status", "Priority", "Username") if self.user.role == UserRole.MANAGER else ("Title", "Status", "Priority")
        self.task_table = Treeview(treeview_frame, columns=columns, show="headings", height=15, bootstyle="info")
        for col in columns:
            self.task_table.heading(col, text=col)
            self.task_table.column(col, width=150 if col == "Title" else 100, anchor="center")
        self.task_table.grid(row=1, column=0, padx=(10, 0), sticky="nsew")

        scrollbar = Scrollbar(treeview_frame, orient=VERTICAL, command=self.task_table.yview, bootstyle="info")
        self.task_table.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, padx=(0, 10), sticky="ns")

        ToolTip(self.task_table, "برای دیدن جزئیات روی تسک دابل کلیک کنید")
        self.task_table.bind("<Double-1>", self._on_task_double_click)
        self.task_table.bind("<<TreeviewSelect>>", self._on_task_select)

        self.empty_label = Label(
            treeview_frame,
            text="No tasks found.",
            font=("Helvetica", 14, "italic"),
            foreground="gray"
        )
        self.empty_label.place(relx=0.5, rely=0.5, anchor="center")
        self.empty_label.lower(self.task_table)

    # ---------- Double Click ----------
    def _on_task_double_click(self, event):
        task = self._get_selected_task()
        if task:
            TaskDetailsView(self, task, self.user, self.task_service)

    # ---------- Load Tasks ----------
    def _load_tasks(self):
        self.task_table.delete(*self.task_table.get_children())

        if self.user.role == UserRole.MANAGER:
            response = self.task_service.get_tasks(current_user=self.user)
        else:
            response = self.task_service.get_task_by_user_id(self.user.id)

        if not response.success:
            messagebox.showerror("Error", response.message)
            self.current_tasks = []
            return

        tasks = response.data or []

        selected_status = self.status_combo.get()
        selected_priority = getattr(self, "priority_combo", None)
        selected_user = getattr(self, "user_combo", None)

        if selected_status != "All":
            tasks = [t for t in tasks if t.status.replace("_", " ").title() == selected_status]

        if selected_priority and selected_priority.get() != "All":
            tasks = [t for t in tasks if t.priority.replace("_", " ").title() == selected_priority.get()]

        if selected_user and selected_user.get() != "All":
            tasks = [t for t in tasks if getattr(t, "user_username", "") == selected_user.get()]

        self.current_tasks = tasks
        for task in tasks:
            if isinstance(task.status, str):
                try:
                    task.status = TaskStatus(task.status)
                except ValueError:
                    print(f"⚠ Unknown status from DB: {task.status}")

            status_label = task.status.value.replace("_", " ").title()

            priority = task.priority
            priority_label = getattr(priority, "value", str(priority)).replace("_", " ").title() \
                if not isinstance(priority, tuple) else str(priority[0]).replace("_", " ").title()

            if self.user.role == UserRole.MANAGER:
                username = getattr(task, "user_username", str(getattr(task, "user_id", "Unknown")))
                self.task_table.insert("", "end", values=(task.title, status_label, priority_label, username))
            else:
                self.task_table.insert("", "end", values=(task.title, status_label, priority_label))
        if not self.current_tasks:
            self.empty_label.lift(self.task_table)
        else:
            self.empty_label.lower(self.task_table)

    # ---------- Helpers ----------
    def _get_selected_task(self):
        selected = self.task_table.selection()
        if not selected:
            return None
        index = self.task_table.index(selected[0])
        if index < 0 or index >= len(self.current_tasks):
            return None
        return self.current_tasks[index]

    # ---------- CRUD ----------
    def _add_task(self):
        AddEditTaskView(self, self.user_service, self.task_service, current_user=self.user, mode="add", callback=self._load_tasks)

    def _edit_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        AddEditTaskView(self, self.user_service, self.task_service, current_user=self.user, mode="edit", task=task, callback=self._load_tasks)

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

    # ---------- Status Promotion ----------
    def _on_task_select(self, event):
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

        if self.user.role == UserRole.DEFAULT_USER:
            if task.status == TaskStatus.TODO:
                next_status = TaskStatus.IN_PROGRESS
            elif task.status == TaskStatus.IN_PROGRESS:
                next_status = TaskStatus.REQUEST_DONE
            else:
                messagebox.showwarning("Warning", "You cannot promote this task further.")
                return

        elif self.user.role == UserRole.MANAGER:
            if task.status == TaskStatus.TODO:
                next_status = TaskStatus.IN_PROGRESS
            elif task.status == TaskStatus.REQUEST_DONE:
                next_status = TaskStatus.DONE
            else:
                messagebox.showinfo("Info", "Task is already done.")
                return

        resp = self.task_service.update_task(task_id=task.id, current_user=self.user, new_status=next_status)
        if resp.success:
            messagebox.showinfo("Success", f"Task promoted to {next_status.value.replace('_', ' ').title()}.")
            self._load_tasks()
        else:
            messagebox.showerror("Error", resp.message or "Failed to promote task.")

    def _back_to_home(self):
        self.main_view.switch_frame("home", self.user)