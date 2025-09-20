from dataclasses import dataclass
from typing import Optional
from CommonLayer.enums.user_role import UserRole
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority

@dataclass(frozen=True)
class User:
    id: int
    username: str
    role: UserRole = UserRole.DEFAULT_USER

@dataclass
class Task:
    id: Optional[int] = None
    title: str = ""
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    owner_id: Optional[int] = None