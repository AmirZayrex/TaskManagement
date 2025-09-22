from ttkbootstrap import Frame, Label, Button, Treeview, Scrollbar, Card, VERTICAL
from BusinessLogicLayer.services.task_service import TaskService
from CommonLayer.dto.user_dto import UserDTO
from PresentationLayer.views.task_details_view import TaskDetailsView
from PresentationLayer.components.tooltip import ToolTip
from tkinter import messagebox

class TaskManagement(Frame):
    def __init__(self, master, main_view, user: UserDTO, task_service: TaskService):
        super().__init__(master)
        self.master = master
        self.main_view = main_view
        self.task_service = task_service
        self.user = user

        self.current_tasks = []

        self._configure_layout()
        self._initialize_widgets()
        self._setup_treeview()
        self._load_tasks()

    def _configure_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def _initialize_widgets(self):
        # کارت اصلی
        self.card = Card(self, padding=(20, 20))
        self.card.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.card.grid_rowconfigure(1, weight=1)
        self.card.grid_columnconfigure(0, weight=1)

        # عنوان خوش آمدگویی
        self.title_label = Label(
            self.card,
            text=f"Welcome {self.user.full_name} ({self.user.role})",
            font=("Helvetica", 16, "bold")
        )
        self.title_label.grid(row=0, column=0, pady=(0, 20), sticky="w")

        # دکمه‌ها
        self.button_frame = Frame(self.card)
        self.button_frame.grid(row=2, column=0, pady=(10, 0), sticky="w")

        self.add_btn = Button(self.button_frame, text="Add Task", bootstyle="success", command=self._add_task)
        self.add_btn.pack(side="left", padx=(0,10))

        self.edit_btn = Button(self.button_frame, text="Edit Task", bootstyle="primary", command=self._edit_task)
        self.edit_btn.pack(side="left", padx=(0,10))

        self.delete_btn = Button(self.button_frame, text="Delete Task", bootstyle="danger", command=self._delete_task)
        self.delete_btn.pack(side="left", padx=(0,10))

        self.update_status_btn = Button(self.button_frame, text="Update Status", bootstyle="info", command=self._update_task_status)
        self.update_status_btn.pack(side="left")

    def _setup_treeview(self):
        if self.user.role == "MANAGER":
            columns = ("Title", "Status", "Priority", "Username")
        else:
            columns = ("Title", "Status", "Priority")

        self.task_table = Treeview(
            self.card,
            columns=columns,
            show="headings",
            height=15,
            bootstyle="secondary"
        )

        for col in columns:
            self.task_table.heading(col, text=col)
            if col == "Title":
                self.task_table.column(col, width=200)
            else:
                self.task_table.column(col, width=100, anchor="center")

        self.task_table.grid(row=1, column=0, sticky="nsew")

        scrollbar = Scrollbar(self.card, orient=VERTICAL, command=self.task_table.yview)
        self.task_table.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, sticky="ns")

        ToolTip(self.task_table, "برای دیدن جزئیات روی تسک دابل کلیک کنید")
        self.task_table.bind("<Double-1>", self._on_task_double_click)

    def _on_task_double_click(self, event):
        selected = self.task_table.selection()
        if not selected:
            return
        index = self.task_table.index(selected[0])
        if index >= len(self.current_tasks):
            return
        task = self.current_tasks[index]
        TaskDetailsView(self, task, self.user, self.task_service)

    def _load_tasks(self):
        self.task_table.delete(*self.task_table.get_children())

        if self.user.role == "DEFAULT_USER":
            response = self.task_service.get_task_by_user_id(self.user.id)
        else:
            response = self.task_service.get_all_tasks()

        if not response.success:
            messagebox.showerror("Error", response.message)
            self.current_tasks = []
            return

        self.current_tasks = response.data or []

        for task in self.current_tasks:
            status_label = getattr(task.status, "value", str(task.status)).replace("_", " ").title()
            priority_label = getattr(task.priority, "value", str(task.priority)).replace("_", " ").title()

            if self.user.role == "MANAGER":
                username = getattr(getattr(task, "user", None), "username", str(getattr(task, "user_id", "Unknown")))
                self.task_table.insert(
                    "", "end",
                    values=(task.title, status_label, priority_label, username)
                )
            else:
                self.task_table.insert(
                    "", "end",
                    values=(task.title, status_label, priority_label)
                )

    def _get_selected_task(self):
        selected = self.task_table.selection()
        if not selected:
            return None
        index = self.task_table.index(selected[0])
        if index < 0 or index >= len(self.current_tasks):
            return None
        return self.current_tasks[index]

    def _add_task(self):
        messagebox.showinfo("Add Task", "Open Add Task dialog here.")

    def _edit_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        messagebox.showinfo("Edit Task", f"Open Edit dialog for task: {task.title}")

    def _delete_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        if not messagebox.askyesno("Confirm", f"Delete task '{task.title}'?"):
            return
        resp = self.task_service.delete_task(task)
        if resp.success:
            messagebox.showinfo("Deleted", "Task deleted successfully.")
            self._load_tasks()
        else:
            messagebox.showerror("Error", resp.message or "Failed to delete task.")

    def _update_task_status(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        messagebox.showinfo("Update Status", f"Update status for task: {task.title}")