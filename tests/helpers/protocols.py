from typing import Protocol, List, Optional
from DataAccessLayer.models.task import Task
from CommonLayer.enums.task_status import TaskStatus

class TaskRepoProtocol(Protocol):
    def add(self, task: Task) -> Task:
        ...

    def get_by_id(self, task_id: int) -> Optional[Task]:
        ...

    def get_by_user_id(self, user_id: int) -> List[Task]:
        ...

    def get_by_status(self, status: TaskStatus) -> List[Task]:
        ...

    def get_all(self) -> List[Task]:
        ...

    def delete(self, task: Task) -> None:
        ...

    def update_task_information(
        self,
        task_id: int,
        new_title: Optional[str] = None,
        new_description: Optional[str] = None,
        new_status: Optional[TaskStatus] = None,
        new_user_id: Optional[int] = None
    ) -> bool:
        ...