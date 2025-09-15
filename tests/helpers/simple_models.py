from CommonLayer.enums.user_role import UserRole
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority

# Base class برای type hint صحیح در تست
class BaseTask:
    user_id: int
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority

class Task(BaseTask):
    def __init__(self, id=None, user_id=None, title=None, description=None,
                 status=TaskStatus.TODO, priority=TaskPriority.MEDIUM):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority

class User:
    def __init__(self, username, role: UserRole):
        self.username = username
        self.role = role