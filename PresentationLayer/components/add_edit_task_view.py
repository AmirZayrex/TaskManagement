from tkinter import StringVar
from ttkbootstrap import Toplevel, Button
from BusinessLogicLayer.services.task_service import TaskService
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority
from ttkbootstrap import Combobox

class AddEditTaskView(Toplevel):
    def __init__(self, master, task_service: TaskService, current_user, mode="add", task=None, callback=None):
        super().__init__(master)

        self.task_service = task_service
        self.current_user = current_user
        self.mode = mode
        self.task = task
        self.callback = callback

        self.title(f"{'add' if mode == 'add' else 'edit'} Task")
        self.geometry("400x300")
        self.resizable(False, False)

        self.title_var = StringVar(value=task.title if task else "")
        self.description_var = StringVar(value=task.description if task else "")
        self.status_var = StringVar(value=task.status if task else TaskStatus.TODO.value)
        self.priority_var = StringVar(value=task.priority if task else TaskPriority.MEDIUM.value)

    def _setup_widgets(self):


