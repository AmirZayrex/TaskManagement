from ttkbootstrap import Toplevel, Frame, Label, DISABLED
from PresentationLayer.components.action_buttons_frame import ActionButtonsFrame
from tkinter import Text
from BusinessLogicLayer.services.task_service import TaskService
from tkinter import messagebox
import logging
from CommonLayer.enums.task_status import TaskStatus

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
        Label(info_frame, text=self.task.status).grid(row=1, column=1, sticky="w", pady=5)

        Label(info_frame, text="Priority:", font=("Helvetica", 12, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        Label(info_frame, text=self.task.priority).grid(row=2, column=1, sticky="w", pady=5)

        Label(info_frame, text="Description:", font=("Helvetica", 12, "bold")).grid(row=3, column=0, sticky="nw",
                                                                                    pady=5)
        description_box = Text(info_frame, wrap="word", height=6, width=40)
        description_box.grid(row=3, column=1, pady=5, sticky="w")
        description_box.insert("1.0", self.task.description or "No description provided.")
        description_box.config(state=DISABLED)

        # فریم دکمه‌ها (Action Buttons)
        btn_frame = Frame(self)
        btn_frame.pack(pady=15)

        self.actions = ActionButtonsFrame(
            parent=btn_frame,
            user_role=self.user.role,
            task_status=self.task.status,
            on_edit=self._on_edit,
            on_delete=self._on_delete,
            on_mark_in_progress=self._on_mark_in_progress,
            on_request_done=self._on_request_done
        )
        self.actions.pack()


    def _on_edit(self):
        pass


    def _on_delete(self):
        try:
            response = self.task_service.delete_task(self.task)
            if response.success:
                logger.info(f"[TaskDetailsView] {response.message}")
                messagebox.showinfo("Success", response.message)
            else:
                logger.warning(f"[TaskDetailsView] {response.message}")
                messagebox.showwarning("warning", response.message)

        except Exception as e:
            logger.error(f"[TaskDetailsView] An error in on_delete: {str(e)}")
            messagebox.showerror('Error', "An error occurred while deleting task")

    def _on_mark_in_progress(self):
        try:
            response = self.task_service.update_task(task_id=self.task.id,
                                                     new_status=TaskStatus.IN_PROGRESS
                                                     )
            if response.success:
                logger.info(f"[TaskDetailsView] {response.message}")
                messagebox.showinfo("Success", response.message)
            else:
                logger.warning(f"[TaskDetailsView] {response.message}")
                messagebox.showwarning("Warning", response.message)

        except Exception as e:
            logger.error(f"[TaskDetailsView] Error: {e}")
            messagebox.showerror('Error', "An error occurred while mark in progress")

    def _on_request_done(self):
        try:
            response = self.task_service.update_task(task_id=self.task.id,
                                                     new_status=TaskStatus.REQUEST_DONE)
            if response.success:
                logger.info(f"[TaskDetailsView] {response.message}")
                messagebox.showinfo("success", response.message)
            else:
                logger.warning(f"[TaskDetailsView] {response.message}")
                messagebox.showwarning("warning", response.message)
        except Exception as e:
            logger.error(f"[TaskDetailsView] Error: {e}")
            messagebox.showerror('Error', "An error occurred while request done")