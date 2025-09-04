from ttkbootstrap import Frame, Button
from CommonLayer.enums.user_role import UserRole


class ActionButtons(Frame):
    def __init__(self, parent, user_role: UserRole, on_add= None, on_edit= None, on_delete= None, on_update_status= None):
        super().__init__(parent)

        if user_role == UserRole.MANAGER:
            Button(self, text="Add Task", width=12, command=on_add).grid(row=0, column=0, padx=5, pady=5)
            Button(self, text="Edit Task", width=12, command=on_edit).grid(row=0, column=1, padx=5, pady=5)
            Button(self, text="Delete Task", width=12, command=on_delete).grid(row=0, column=2, padx=5, pady=5)

        elif user_role == UserRole.DEFAULT_USER:
            Button(self, text="Update Status", width=15, command=on_update_status).grid(row=0, column=0, padx=5, pady=5)
