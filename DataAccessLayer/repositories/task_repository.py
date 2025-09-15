from typing import Optional, List
from sqlalchemy import update
from DataAccessLayer.repositories.base_repository import BaseRepository
from DataAccessLayer.models.task import Task
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority
from sqlalchemy.orm import Session

class TaskRepository(BaseRepository[Task]):
    def __init__(self, session: Session):
        super().__init__(session, Task)

    def get_by_id(self, task_id: int) -> Optional[Task]:
        return self.first_where(Task.id == task_id)

    def get_by_user_id(self, user_id: int) -> List[Task]:
        return self.list_by_filter(user_id=user_id)

    def get_by_status(self, task_status: TaskStatus) -> List[Task]:
        return self.list_by_filter(status=task_status)

    def get_by_priority(self, task_priority: TaskPriority) -> List[Task]:
        return self.list_by_filter(priority=task_priority)

    def get_all(self) -> List[Task]:
        return self.list_by_filter()

    def update_task_status(self, task_id: int, new_status: TaskStatus) -> bool:
        stmt = (
            update(Task)
            .where(Task.id == task_id)
            .values(status=new_status)
        )
        result = self.session.execute(stmt)
        self.session.commit()
        return bool(result.rowcount and result.rowcount > 0)

    def update_task_information(
            self,
            task_id: int,
            new_title: Optional[str] = None,
            new_description: Optional[str] = None,
            new_status: Optional[TaskStatus] = None,
            new_priority: Optional[TaskPriority]  = None,
            new_user_id: Optional[int] = None
    ) -> bool:
        update_values = {}

        if new_title is not None:
            update_values["title"] = new_title
        if new_description is not None:
            update_values["description"] = new_description
        if new_status is not None:
            update_values["status"] = new_status
        if new_priority is not None:
            update_values["priority"] = new_priority
        if new_user_id is not None:
            update_values["user_id"] = new_user_id

        if not update_values:
            return False  # هیچ مقداری برای آپدیت داده نشده

        stmt = (
            update(Task)
            .where(Task.id == task_id)
            .values(**update_values)
        )
        result = self.session.execute(stmt)
        self.session.commit()
        return bool(result.rowcount and result.rowcount > 0)

