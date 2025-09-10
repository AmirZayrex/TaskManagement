from ttkbootstrap import Toplevel, Button, Frame, Label, Entry, Text
from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority
from ttkbootstrap import Combobox
from tkinter import messagebox
import logging

logger = logging.getLogger(__name__)


class AddEditTaskView(Toplevel):
    def __init__(self, master, user_service: UserService, task_service: TaskService, current_user, mode="add", task=None, callback=None):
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


    def _configure_layout(self):
        self.title(self._title)
        self.resizable(False, False)
        self.geometry("500x500")


    def _setup_widgets(self):
        form = Frame(self)
        form.grid(row=0, column=0, padx=50, pady=50)
        row=0

        # Title
        title_lbl = Label(form, text=f"{self._title} ✍️")
        title_lbl.grid(row=row, column=0, pady=(0,20))
        row += 1

        # User
        Label(form, text="User:").grid(row=row, column=0, padx=10, pady=10)
        self.user_combo = Combobox(form, state='readonly')
        self.user_combo.grid(row=row, column=1, padx=10, pady=10)
        row +=1

        # Load users from UserService
        response = self.user_service.get_all_default_users()
        if response.success:
            self.users = response.data
            self.user_combo['values'] = [u.username for u in self.users]
            if self.mode == 'edit' and self.task and self.task.user:
                self.user_combo.set(self.task.user.username)
        row += 1

        # Title
        Label(form, text="Title:").grid(row=row, column=0, pady=10, padx=10)
        self.title_entry = Entry(form, width=30)
        self.title_entry.grid(row=row, column=1, pady=10, padx=10)
        if self.mode == 'edit' and self.task:
            self.title_entry.insert(0, self.task.title)
        row +=1

        # Status
        if self.mode == 'edit':
            Label(form, text="Status:").grid(row=row, column=0, padx=10, pady=10)
            allowed_statuses = [TaskStatus.IN_PROGRESS, TaskStatus.REQUEST_DONE]
            self.status_combo = Combobox(form,
                                         values=[s.value.replace("_", " ").title() for s in allowed_statuses],
                                         state='readonly')
            self.status_combo.grid(row=row, column=1, padx=10, pady=10)

            if self.task and self.task.status:
                self.status_combo.set(self.task.status.value.replace("_", " ").title())
            row +=1

        # Priority
        Label(form, text="Priority:").grid(row=row, column=0, padx=10, pady=10)
        self.priority_combo = Combobox(form,
                                  values=[p.value.replace("_", "").title() for p in TaskPriority],
                                  state='readonly')
        self.priority_combo.grid(row=row, column=1, padx=10, pady=10)

        if self.mode == 'edit' and self.task and self.task.priority:
            self.priority_combo.set(self.task.priority.value.replace("_", " ").title())
        elif self.mode == 'add':
            self.priority_combo.set(TaskPriority.MEDIUM.value.replace("_", " ").title())

        row += 1

        # Description
        Label(form, text="Description:").grid(row=row, column=0, padx=10, pady=10)
        self.desc_text = Text(form, height=8, width=50, wrap="word")
        self.desc_text.grid(row=row +1, column=0, columnspan=2, padx=5, pady=10)

        if self.mode == 'edit' and self.task.description:
            self.desc_text.insert("1.0", self.task.description or '')
        row += 2

        # Save Button
        Button(form,
               text=f"{'Add' if self.mode == 'add' else 'Apply Updates'}",
               bootstyle="outline-success",
               command=self._handle_save_task).grid(row=row, column=0, columnspan=2, pady=10)

    def _handle_save_task(self):
        username = self.user_combo.get()
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", "end").strip()

        # Priority To Enum
        priority_str = self.priority_combo.get().replace(" ", "_").lower()
        priority = TaskPriority(priority_str)

        # Status To Enum (فقط در حالت ویرایش)
        status = None
        if self.mode == "edit":
            status_str = self.status_combo.get().replace(" ", "_").lower()
            status = TaskStatus(status_str)

        # پیدا کردن user_id از روی username
        user_id = next((u.id for u in self.users if u.username == username), None)

        try:
            if self.mode == "add":
                # ساخت Task جدید
                from DataAccessLayer.models.task import Task
                new_task = Task(
                    title=title,
                    description=description,
                    priority=priority,
                    status=TaskStatus.TODO,  # همیشه TODO در زمان ایجاد
                    user_id=user_id
                )
                resp = self.task_service.add_task(new_task, self.current_user)
            else:
                # بروزرسانی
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

        except Exception as e:
            logger.error(f"[AddEditTaskView] Save task error: {e}")
            messagebox.showerror("Error", "An unexpected error occurred.")

    def _handle_successful_save(self, message: str):
        """اگر عملیات موفق بود"""
        logger.info(f"[AddEditTaskView] {message}")
        messagebox.showinfo("Success", message)

        if self.callback:
            self.callback()  # مثلا رفرش جدول در TaskManagement

        self.destroy()