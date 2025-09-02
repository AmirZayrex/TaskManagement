from typing import Optional, List
from DataAccessLayer.repositories.base_repository import BaseRepository
from DataAccessLayer.models.task import Task
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority
from sqlalchemy.orm import Session

class TaskRepository(BaseRepository[Task]):
    def __init__(self, session: Session):
        self.session = session
        super().__init__(session, Task)

    def get_by_id(self, task_id: int) -> Optional[Task]:
        return self.first_where(Task.id == task_id)

    def get_by_user_id(self, user_id: int) -> List[Task]:
        return self.list_by_filter(user_id=user_id)

    def get_by_status(self, task_status: TaskStatus) -> List[Task]:
        return self.list_by_filter(task_status=task_status)

    def get_by_priority(self, task_priority: TaskPriority) -> List[Task]:
        return self.list_by_filter(task_priority=task_priority)

    def get_all(self) -> List[Task]:
        return self.list_by_filter()