from ttkbootstrap import Frame, Label, Treeview, Scrollbar, VERTICAL
from BusinessLogicLayer.services.task_service import TaskService
from CommonLayer.dto.user_dto import UserDTO
from PresentationLayer.views.task_details_view import TaskDetailsView
from PresentationLayer.components.tooltip import ToolTip
from tkinter import messagebox


# TODO: Add Add Task Button
class TaskManagement(Frame):
    def __init__(self, master, main_view, user: UserDTO, task_service: TaskService):
        super().__init__(master)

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
        self.form_frame = Frame(self)
        self.form_frame.grid(row=0, column=0, padx=50, pady=50)

        title_label = Label(
            self.form_frame,
            text=f"Welcome {self.user.full_name} ({self.user.role})",
            font=("Helvetica", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 20))

    def _setup_treeview(self):
        if self.user.role == "MANAGER":
            columns = ("Title", "Status", "Priority", "Username")
        else:
            columns = ("Title", "Status", "Priority")

        self.task_table = Treeview(
            self.form_frame,
            columns=columns,
            show="headings",
            height=15
        )

        for col in columns:
            self.task_table.heading(col, text=col)
            if col == "Title":
                self.task_table.column(col, width=200)
            else:
                self.task_table.column(col, width=100, anchor="center")

        self.task_table.grid(row=1, column=0, sticky="nsew")

        # Scrollbar کنار Treeview
        scrollbar = Scrollbar(self.form_frame, orient=VERTICAL, command=self.task_table.yview)
        self.task_table.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, sticky="ns")

        # Tooltip برای راهنمای کاربر
        ToolTip(self.task_table, "برای دیدن جزئیات روی تسک دابل ‌کلیک کنید")

        # Bind باز شدن پنجره جزئیات با دابل کلیک
        self.task_table.bind("<Double-1>", self._on_task_double_click)

    def _on_task_double_click(self, event):
        selected = self.task_table.selection()
        if not selected:
            return
        index = self.task_table.index(selected[0])
        task = self.current_tasks[index]
        TaskDetailsView(self, task, self.user, self.task_service)

    def _load_tasks(self):
        # پاک کردن جدول قبل از پر کردن مجدد
        self.task_table.delete(*self.task_table.get_children())

        # گرفتن داده‌ها از TaskService
        if self.user.role == "DEFAULT_USER":
            response = self.task_service.get_task_by_user_id(self.user.id)
        else:
            response = self.task_service.get_all_tasks()

        if not response.success:
            messagebox.showerror("Error", response.message)
            self.current_tasks = []
            return

        self.current_tasks = response.data or []

        # پر کردن جدول
        for task in self.current_tasks:
            # فرمت خوانا برای Status و Priority
            status_label = task.status.value.replace("_", " ").title()
            priority_label = task.priority.value.replace("_", " ").title() if hasattr(task.priority, "value") else str(
                task.priority)

            if self.user.role == "MANAGER":
                self.task_table.insert(
                    "", "end",
                    values=(task.title, status_label, priority_label, task.user.username)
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
        # TODO: اینجا می‌تونی AddEditTaskView(mode="add") رو باز کنی
        messagebox.showinfo("Add Task", "Open Add Task dialog here.")

    def _edit_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        # TODO: اینجا می‌تونی AddEditTaskView(mode="edit", task=task) رو باز کنی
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
            self._load_tasks()  # رفرش لیست بعد از حذف
        else:
            messagebox.showerror("Error", resp.message or "Failed to delete task.")

    def _update_task_status(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return
        # TODO: اینجا می‌تونی یک دیالوگ انتخاب Status باز کنی یا مستقیم به DONE تغییر بدی (اگر Business Rule اجازه می‌ده)
        messagebox.showinfo("Update Status", f"Update status for task: {task.title}")