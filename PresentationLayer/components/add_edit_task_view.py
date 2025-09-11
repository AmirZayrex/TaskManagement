from ttkbootstrap import Toplevel, Button, Frame, Label, Entry, Text, Combobox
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
        self.mode = mode
        self.task = task
        self.callback = callback

        self._title = f"{'Add' if self.mode == 'add' else 'Edit'} Task"
        self._configure_layout()
        self._setup_widgets()

    # ---------------------- Layout ---------------------- #
    def _configure_layout(self):
        self.title(self._title)
        self.resizable(False, False)
        self.geometry("500x500")
        self.grab_set()

    def _setup_widgets(self):
        form = Frame(self)
        form.grid(row=0, column=0, padx=50, pady=50)
        row = 0

        # Header
        Label(form, text=f"{self._title} ✍️").grid(row=row, column=0, columnspan=2, pady=(0, 20))
        row += 1

        # User
        Label(form, text="User:").grid(row=row, column=0, padx=10, pady=10)
        self.user_combo = Combobox(form, state='readonly')
        self.user_combo.grid(row=row, column=1, padx=10, pady=10)
        row += 1

        response = self.user_service.get_all_default_users()
        self.users = response.data if response.success else []
        self.user_combo['values'] = [u.username for u in self.users]
        if self.mode == 'edit' and self.task and self.task.user:
            self.user_combo.set(self.task.user.username)

        # Title
        Label(form, text="Title:").grid(row=row, column=0, padx=10, pady=10)
        self.title_entry = Entry(form, width=30)
        self.title_entry.grid(row=row, column=1, padx=10, pady=10)
        if self.mode == 'edit' and self.task:
            self.title_entry.insert(0, self.task.title)
        row += 1

        # Status (only in edit mode)
        if self.mode == 'edit':
            Label(form, text="Status:").grid(row=row, column=0, padx=10, pady=10)
            allowed_statuses = [TaskStatus.IN_PROGRESS, TaskStatus.REQUEST_DONE]
            self.status_combo = Combobox(
                form,
                values=[s.value.replace("_", " ").title() for s in allowed_statuses],
                state='readonly'
            )
            self.status_combo.grid(row=row, column=1, padx=10, pady=10)
            if self.task and self.task.status:
                self.status_combo.set(self.task.status.value.replace("_", " ").title())
            row += 1

        # Priority
        Label(form, text="Priority:").grid(row=row, column=0, padx=10, pady=10)
        self.priority_combo = Combobox(
            form,
            values=[p.value.replace("_", " ").title() for p in TaskPriority],
            state='readonly'
        )
        self.priority_combo.grid(row=row, column=1, padx=10, pady=10)
        if self.mode == 'edit' and self.task and self.task.priority:
            self.priority_combo.set(self.task.priority.value.replace("_", " ").title())
        else:
            self.priority_combo.set(TaskPriority.MEDIUM.value.replace("_", " ").title())
        row += 1

        # Description
        Label(form, text="Description:").grid(row=row, column=0, padx=10, pady=10)
        self.desc_text = Text(form, height=8, width=50, wrap="word")
        self.desc_text.grid(row=row + 1, column=0, columnspan=2, padx=5, pady=10)
        if self.mode == 'edit' and self.task and self.task.description:
            self.desc_text.insert("1.0", self.task.description)
        row += 2

        # Save Button
        Button(
            form,
            text=f"{'Add' if self.mode == 'add' else 'Apply Updates'}",
            bootstyle="outline-success",
            command=self._handle_save_task
        ).grid(row=row, column=0, columnspan=2, pady=10)

    # ---------------------- Helper Methods ---------------------- #
    def _convert_priority(self, value: str) -> TaskPriority:
        try:
            return TaskPriority(value.replace(" ", "_").lower())
        except ValueError:
            return TaskPriority.MEDIUM

    def _convert_status(self, value: str) -> TaskStatus:
        try:
            return TaskStatus(value.replace(" ", "_").lower())
        except ValueError:
            return TaskStatus.TODO

    def _get_selected_user_id(self):
        username = self.user_combo.get()
        return next((u.id for u in self.users if u.username == username), None)

    def _get_selected_priority(self):
        return self._convert_priority(self.priority_combo.get())

    def _get_selected_status(self):
        if self.mode == "edit":
            return self._convert_status(self.status_combo.get())
        return None

    # ---------------------- Validation Methods ---------------------- #
    def _validate_user(self):
        if self._get_selected_user_id() is None:
            messagebox.showwarning("Validation Error", "Please select a user.")
            return False
        return True

    def _validate_title(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Validation Error", "Title cannot be empty")
            return False
        return True

    def _validate_duplicate_task(self):
        user_id = self._get_selected_user_id()
        title = self.title_entry.get().strip()
        if self.mode == "add":
            duplicate = self.task_service.is_duplicate_task(user_id=user_id, title=title)
        else:
            duplicate = self.task_service.is_duplicate_task(user_id=user_id, title=title, exclude_task_id=self.task.id)
        if duplicate:
            messagebox.showwarning("Validation Error", f"A task with the title '{title}' already exists for this user.")
            return False
        return True

    def _validate_inputs(self):
        return self._validate_user() and self._validate_title() and self._validate_duplicate_task()

    # ---------------------- Main Save Handler ---------------------- #
    def _handle_save_task(self):
        if not self._validate_inputs():
            return

        user_id = self._get_selected_user_id()
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", "end").strip()
        priority = self._get_selected_priority()
        status = self._get_selected_status()

        try:
            from DataAccessLayer.models.task import Task

            if self.mode == "add":
                task_obj = Task(
                    title=title,
                    description=description,
                    priority=priority,
                    status=TaskStatus.TODO,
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
                self._handle_successful_save(resp.message)
            else:
                messagebox.showwarning("Failed", resp.message or "Operation failed.")

        except ValueError as ve:
            logger.warning(f"[AddEditTaskView] Validation error: {ve}")
            messagebox.showwarning("Validation Error", str(ve))

        except ConnectionError as ce:
            logger.error(f"[AddEditTaskView] Database connection error: {ce}")
            messagebox.showerror("Database Error", "Could not connect to the database.")

        except Exception as e:
            logger.exception(f"[AddEditTaskView] Unexpected error: {e}")
            messagebox.showerror("Error", "An unexpected error occurred.")

    # ---------------------- Success Handler ---------------------- #
    def _handle_successful_save(self, message: str):
        logger.info(f"[AddEditTaskView] {message}")
        messagebox.showinfo("Success", message)
        if self.callback:
            self.callback()
        self.destroy()