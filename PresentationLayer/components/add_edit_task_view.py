from ttkbootstrap import Toplevel, Frame, Label, Entry, Text, Combobox, Button
from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority
from tkinter import messagebox
import logging

logger = logging.getLogger(__name__)


class AddEditTaskView(Toplevel):
    def __init__(self, master, user_service: UserService, task_service: TaskService,
                 current_user, mode="add", task=None, callback=None):
        super().__init__(master)
        self.user_service = user_service
        self.task_service = task_service
        self.current_user = current_user
        self.mode = mode  # "add" | "edit"
        self.task = task
        self.callback = callback

        self._setup_layout()
        self._setup_widgets()

    # ---------------------------
    # UI setup
    def _setup_layout(self):
        self.title(f"{'Add' if self.mode == 'add' else 'Edit'} Task")
        self.resizable(False, False)
        self.geometry("500x500")
        self.grab_set()

    def _setup_widgets(self):
        frame = Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        row = 0
        # --- Header
        Label(
            frame,
            text=f"{'Add' if self.mode == 'add' else 'Edit'} Task ✍️",
            font=("Helvetica", 16, 'bold')
        ).grid(row=row, column=0, columnspan=2, pady=(0, 20), sticky="n")
        row += 1

        # --- User combo
        Label(frame, text="User:").grid(row=row, column=0, padx=10, pady=10, sticky="w")
        self.user_combo = Combobox(frame, state='readonly', width=30)
        self.user_combo.grid(row=row, column=1, padx=10, pady=10, sticky="ew")
        row += 1

        users_resp = self.user_service.get_all_default_users()
        self.users = users_resp.data if users_resp else []
        self.user_combo["values"] = [u.username for u in self.users]

        if self.mode == "edit" and self.task:
            user = next((u for u in self.users if u.id == getattr(self.task, "user_id", None)), None)
            if user:
                self.user_combo.set(user.username)

        # --- Title
        Label(frame, text="Title:").grid(row=row, column=0, padx=10, pady=10, sticky="w")
        self.title_entry = Entry(frame, width=40)
        self.title_entry.grid(row=row, column=1, padx=10, pady=10, sticky="ew")
        if self.mode == "edit" and self.task:
            self.title_entry.insert(0, self.task.title)
        row += 1

        # --- Status (only edit)
        if self.mode == "edit":
            Label(frame, text="Status:").grid(row=row, column=0, padx=10, pady=10, sticky="w")
            allowed_statuses = [TaskStatus.IN_PROGRESS, TaskStatus.REQUEST_DONE, TaskStatus.DONE]
            self.status_combo = Combobox(
                frame,
                values=[s.value.replace("_", " ").title() for s in allowed_statuses],
                state="readonly", width=30
            )
            self.status_combo.grid(row=row, column=1, padx=10, pady=10, sticky="ew")

            if self.task and self.task.status:
                status_str = (
                    self.task.status.value.replace("_", " ").title()
                    if isinstance(self.task.status, TaskStatus)
                    else str(self.task.status).replace("_", " ").title()
                )
                self.status_combo.set(status_str)
            row += 1
        else:
            self.status_combo = None

        # --- Priority
        Label(frame, text="Priority:").grid(row=row, column=0, padx=10, pady=10, sticky="w")
        self.priority_combo = Combobox(
            frame,
            values=[p.label.title() for p in TaskPriority],
            state='readonly', width=30
        )
        self.priority_combo.grid(row=row, column=1, padx=10, pady=10, sticky="ew")
        if self.mode == "edit" and self.task and self.task.priority:
            priority = self.task.priority
            if isinstance(priority, TaskPriority):
                self.priority_combo.set(priority.label.title())
            elif isinstance(priority, tuple):
                self.priority_combo.set(str(priority[0]).title())
            else:
                self.priority_combo.set(str(priority).title())
        else:
            self.priority_combo.set(TaskPriority.MEDIUM.label.title())
        row += 1

        # --- Description
        Label(frame, text="Description:").grid(row=row, column=0, padx=10, pady=10, sticky="nw")
        self.desc_text = Text(frame, height=8, width=40, wrap='word')
        self.desc_text.grid(row=row, column=1, padx=10, pady=10, sticky="ew")
        if self.mode == "edit" and self.task and self.task.description:
            self.desc_text.insert("1.0", self.task.description)
        row += 1

        # --- Save button
        Button(
            frame,
            text=f"{'Add Task' if self.mode == 'add' else 'Apply Updates'} ☑️",
            bootstyle="success-outline",
            command=self._handle_save_task
        ).grid(row=row, column=0, columnspan=2, pady=(20, 10))

        # make column 1 expandable
        frame.columnconfigure(1, weight=1)

    # ---------------------------
    # Helpers
    def _get_selected_user_id(self):
        username = self.user_combo.get()
        return next((u.id for u in self.users if u.username == username), None)

    def _convert_priority(self, value: str) -> TaskPriority:
        for p in TaskPriority:
            if p.label.title() == value:
                return p
        return TaskPriority.MEDIUM

    def _convert_status(self, value: str) -> TaskStatus:
        if not value:
            return TaskStatus.TODO
        for s in TaskStatus:
            if s.value.replace("_", " ").title() == value:
                return s
        return TaskStatus.TODO

    def _validate_inputs(self):
        if self._get_selected_user_id() is None:
            messagebox.showwarning("Validation Error", "Please select a user.")
            return False
        if not self.title_entry.get().strip():
            messagebox.showwarning("Validation Error", "Title cannot be empty.")
            return False

        user_id = self._get_selected_user_id()
        title = self.title_entry.get().strip()

        if self.mode == "add":
            if self.task_service.is_duplicate_task(user_id=user_id, title=title):
                messagebox.showwarning("Validation Error", f"Task '{title}' already exists for this user.")
                return False
        else:
            if self.task_service.is_duplicate_task(user_id=user_id, title=title, exclude_task_id=self.task.id):
                messagebox.showwarning("Validation Error", f"Task '{title}' already exists for this user.")
                return False
        return True

    def _handle_save_task(self):
        if not self._validate_inputs():
            return

        user_id = self._get_selected_user_id()
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", "end").strip() or None
        priority = self._convert_priority(self.priority_combo.get())
        status = self._convert_status(self.status_combo.get()) if self.mode == "edit" else TaskStatus.TODO

        try:
            from DataAccessLayer.models.task import Task
            if self.mode == "add":
                task_obj = Task(
                    title=title,
                    description=description,
                    priority=priority,
                    status=status,
                    user_id=user_id
                )
                resp = self.task_service.add_task(task_obj, self.current_user)
            else:
                resp = self.task_service.update_task(
                    task_id=self.task.id,
                    current_user=self.current_user,
                    new_title=title,
                    new_description=description,
                    new_priority=priority,
                    new_status=status,
                    new_user_id=user_id
                )

            if resp.success:
                messagebox.showinfo("Success", resp.message)
                if self.callback:
                    self.callback()
                self.destroy()
            else:
                messagebox.showwarning("Failed", resp.message or "Operation failed.")
        except Exception as e:
            logger.exception(f"[AddEditTaskView] Error: {e}")
            messagebox.showerror("Error", "An unexpected error occurred.")