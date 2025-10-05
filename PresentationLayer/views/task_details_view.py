from ttkbootstrap import Toplevel, Frame, Label, DISABLED, Button
from tkinter import Text
from BusinessLogicLayer.services.task_service import TaskService
import logging


logger = logging.getLogger(__name__)

class TaskDetailsView(Toplevel):
    def __init__(self, master, task, current_user, task_service: TaskService):
        super().__init__(master)
        self.task = task
        self.user = current_user
        self.task_service = task_service

        self._setup_configure_layout()
        self._setup_widgets()


    def _setup_configure_layout(self):
        self.title(f"Task Details - {self.task.title}")
        self.geometry("400x300")
        self.resizable(False, False)

    def _setup_widgets(self):
        # اطلاعات تسک
        info_frame = Frame(self)
        info_frame.pack(padx=20, pady=10, fill="x")

        Label(info_frame, text="Title:", font=("Helvetica", 12, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        Label(info_frame, text=self.task.title).grid(row=0, column=1, sticky="w", pady=5)

        Label(info_frame, text="Status:", font=("Helvetica", 12, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        status_label = getattr(self.task.status, "value", str(self.task.status)).replace("_", " ").title()
        Label(info_frame, text=status_label).grid(row=1, column=1, sticky="w", pady=5)

        Label(info_frame, text="Priority:", font=("Helvetica", 12, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        priority_label = getattr(self.task.priority, "value", str(self.task.priority)).replace("_", " ").title() \
            if not isinstance(self.task.priority, tuple) else str(self.task.priority[0]).replace("_", " ").title()
        Label(info_frame, text=priority_label).grid(row=2, column=1, sticky="w", pady=5)

        Label(info_frame, text="Description:", font=("Helvetica", 12, "bold")).grid(row=3, column=0, sticky="nw",
                                                                                    pady=5)
        description_box = Text(info_frame, wrap="word", height=6, width=30)
        description_box.grid(row=4, column=1, pady=5, sticky="w")
        description_box.insert("1.0", self.task.description or "No description provided.")
        description_box.config(state=DISABLED)

        self.back_btn = Button(
            info_frame,
            text="Back",
            style="outline-danger",
            command=self._close_view,
            width=8
        )
        self.back_btn.grid(row=5, column=1, pady=5)

    def _close_view(self):
        self.destroy()
