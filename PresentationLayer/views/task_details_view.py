from ttkbootstrap import Toplevel, Label, Button, Frame

class TaskDetailsView(Toplevel):
    def __init__(self, master, task, current_user, task_service, callback=None):
        super().__init__(master)
        self.task = task
        self.user = current_user
        self.task_service = task_service
        self.callback = callback

        self.title(f"Task Details - {task.title}")
        self.geometry("400x300")
        self.resizable(False, False)

        self._setup_widgets()

    def _setup_widgets(self):
        Label(self, text=f"Title: {self.task.title}", font=("Helvetica", 14, "bold")).pack(pady=5)
        Label(self, text=f"Status: {self.task.status}").pack(pady=5)
        Label(self, text=f"Priority: {self.task.priority}").pack(pady=5)
        Label(self, text=f"Description:\n{self.task.description}", wraplength=350, justify="left").pack(pady=10)

        btn_frame = Frame(self)
        btn_frame.pack(pady=10)

        # Default User فقط روی تسک خودش دسترسی داره
        if self.user.role == "MANAGER" or self.task.user.id == self.user.id:
            Button(btn_frame, text="Edit Task", bootstyle="info", width=10, command=self._edit_task).grid(row=0, column=0, padx=5)
            Button(btn_frame, text="Delete Task", bootstyle="danger", width=10, command=self._delete_task).grid(row=0, column=1, padx=5)

    def _edit_task(self):
        # TODO: نمایش فرم ویرایش (یا Toplevel دیگر)
        print("Edit task clicked!")

    def _delete_task(self):
        response = self.task_service.delete_task(self.task)
        if response.success and self.callback:
            self.callback()  # جدول HomeView آپدیت بشه
        self.destroy()
