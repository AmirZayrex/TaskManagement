from typing import Optional, List, cast
from sqlalchemy.orm import Session
from DataAccessLayer.models.task import Task
from sqlalchemy import select
from CommonLayer.enums.task_status import TaskStatus


class TaskRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_task(self, task: Task) -> Optional[Task]:
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def get_task_by_task_id(self, task_id: int) -> Optional[Task]:
        return self.session.get(Task, task_id)

    def get_task_by_user_id(self, user_id: int) -> List[Task]:
        stmt = select(Task).where(Task.user_id == user_id)
        tasks = self.session.scalars(stmt).all()
        return cast(List[Task], tasks)

    def get_all_tasks(self) -> List[Task]:
        stmt = select(Task)
        tasks = cast(List[Task], self.session.scalars(stmt).all())
        return tasks

    def delete_task(self, task: Task) -> None:
        self.session.delete(task)
        self.session.commit()

    def get_task_by_status(self, status: TaskStatus) -> List[Task]:
        stmt = select(Task).where(Task.status == status)
        tasks = list(self.session.scalars(stmt).all())
        return tasks