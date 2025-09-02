from dataclasses import dataclass
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority

@dataclass
class TaskDTO:
    id: int
    title: str
    status: TaskStatus
    priority: TaskPriority
    user_id: int