from typing import Optional, List
from DataAccessLayer.models.task import Task
from CommonLayer.enums.task_status import TaskStatus
from tests.helpers.protocols import TaskRepoProtocol


class FakeTask:
    """نسخه ساده Task برای تست با id و user_id و title"""
    def __init__(self, id: int, title: str, user_id: int, status: TaskStatus = TaskStatus.TODO):
        self.id=id
        self.title=title
        self.user_id=user_id
        self.status=status
        self.description=""

class FakeRepository(TaskRepoProtocol):
    """Repository فیک برای تست TaskService"""
    def __init__(self, tasks: Optional[List[Task]] = None):
        self.tasks = tasks or []

    def add(self, task: Task) -> Task:
        self.tasks.append(task)
        return task

    def get_by_id(self, task_id: int) -> Optional[Task]:
        return next((t for t in self.tasks if t.id == task_id), None)

    def get_by_user_id(self, user_id: int) -> List[Task]:
        return [t for t in self.tasks if t.user_id == user_id]

    def get_by_status(self, status: TaskStatus) -> List[Task]:
        return [t for t in self.tasks if t.status == status]

    def get_all(self) -> List[Task]:
        return self.tasks

    def delete(self, task: Task) -> None:
        self.tasks = [t for t in self.tasks if t.id != task.id]

    def update_task_information(
        self,
        task_id: int,
        new_title: Optional[str] = None,
        new_description: Optional[str] = None,
        new_status: Optional[TaskStatus] = None,
        new_user_id: Optional[int] = None
    ) -> bool:
        task = self.get_by_id(task_id)
        if not task:
            return False
        if new_title:
            task.title = new_title
        if new_description:
            task.description = new_description
        if new_status:
            task.status = new_status
        if new_user_id:
            task.user_id = new_user_id
        return True