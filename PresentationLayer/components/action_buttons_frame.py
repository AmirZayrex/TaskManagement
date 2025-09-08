from ttkbootstrap import Frame, Button
from CommonLayer.enums.user_role import UserRole
from CommonLayer.enums.task_status import TaskStatus

class ActionButtonsFrame(Frame):
    def __init__(
        self,
        parent,
        user_role: UserRole,
        task_status: TaskStatus,
        on_edit=None,
        on_delete=None,
        on_update_status=None,
        on_mark_in_progress=None,
        on_request_done=None
    ):
        super().__init__(parent)

        self.user_role = user_role
        self.task_status = task_status

        # callback
        self.on_edit = on_edit or (lambda: None)
        self.on_delete = on_delete or (lambda: None)
        self.on_update_status = on_update_status or (lambda: None)
        self.on_mark_in_progress = on_mark_in_progress or (lambda : None)
        self.on_request_done = on_request_done or (lambda : None)

        if self.user_role == UserRole.MANAGER:
            self._setup_only_manager_buttons()
        elif self.user_role == UserRole.DEFAULT_USER:
            self._setup_only_user_buttons()



    def _setup_only_manager_buttons(self):
        Button(self, text="Edit Task",
               bootstyle="info",
               width=12,
               command=self.on_edit).grid(row=0, column=0, padx=5, pady=5)

        Button(self,
               text="Delete Task",
               bootstyle="danger",
               width=12,
               command=self.on_delete).grid(row=0, column=1, padx=5, pady=5)

    def _setup_only_user_buttons(self):
        if self.task_status == TaskStatus.TODO:
            Button(self,
                   text="Mark as in progress",
                   bootstyle="success",
                   width=16,
                   command=self.on_mark_in_progress).grid(row=0, column=0, padx=5, pady=5)
        elif self.task_status == TaskStatus.IN_PROGRESS:
            Button(self,
                   text="Request Done",
                   bootstyle="secondary",
                   width=16,
                   command=self.on_request_done).grid(row=0, column=1, padx=5, pady=5)

