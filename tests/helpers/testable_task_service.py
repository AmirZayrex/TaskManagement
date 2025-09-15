import logging
from typing import Optional
from CommonLayer.models.response import Response
from CommonLayer.decorators.performance_logger import performance_logger
from CommonLayer.decorators.enforce_types import enforce_types
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority
from CommonLayer.enums.user_role import UserRole
from tests.helpers.simple_models import Task, BaseTask, User
from tests.helpers.mock import FakeTaskRepo

logger = logging.getLogger(__name__)

class ServiceForTest:
    """نسخه TaskService برای تست unit با FakeRepo و Task/User ساده"""

    def __init__(self, task_repo: FakeTaskRepo):
        self._task_repo = task_repo

    @performance_logger
    @enforce_types
    def add_task(self, task: BaseTask, current_user) -> Response:
        if current_user.role != UserRole.MANAGER:
            return Response(success=False, message="Only managers can add tasks for users.")

        if self.is_duplicate_task(task.user_id, task.title):
            return Response(success=False, message="A task with this title already exist for this user.")

        try:
            created_task = self._task_repo.add(task)
            # برای تست، همان Task ساده را برمی‌گردانیم
            task_dto = created_task
            logger.info(f"[TaskService] Task added successfully, task_id={created_task.id}, by_user={current_user.username}")
            return Response(success=True, message="Task added successfully.", data=task_dto)
        except Exception as e:
            logger.error(f"[TaskService] Add task error: {e}")
            return Response(success=False, message="An error occurred while adding the task.")

    @performance_logger
    @enforce_types
    def update_task(self,
                    task_id: int,
                    current_user,
                    new_title: Optional[str] = None,
                    new_description: Optional[str] = None,
                    new_status: Optional[TaskStatus] = None,
                    new_priority: Optional[TaskPriority] = None,
                    new_user_id: Optional[int] = None
                    ) -> Response:
        task = self._task_repo.get_by_id(task_id)
        if not task:
            return Response(success=False, message="Task not found.")

        if current_user.role == UserRole.DEFAULT_USER:
            if new_status:
                if task.status == TaskStatus.TODO and new_status != TaskStatus.IN_PROGRESS:
                    return Response(success=False, message="You can only move task to In Progress.")
                if task.status == TaskStatus.IN_PROGRESS and new_status != TaskStatus.REQUEST_DONE:
                    return Response(success=False, message="You can only request task to be done.")
                if task.status in [TaskStatus.REQUEST_DONE, TaskStatus.DONE]:
                    return Response(success=False, message="You cannot update this task anymore.")
            if any([new_title, new_description, new_user_id]):
                return Response(success=False, message="You are not allowed to update task details.")

        elif current_user.role == UserRole.MANAGER:
            if new_status:
                if task.status == TaskStatus.REQUEST_DONE and new_status != TaskStatus.DONE:
                    return Response(success=False, message="Manager can only approve task to Done.")
                if task.status != TaskStatus.REQUEST_DONE and new_status == TaskStatus.DONE:
                    return Response(success=False, message="Task must be requested done first.")

        updated = self._task_repo.update_task_information(
            task_id=task_id,
            new_title=new_title,
            new_description=new_description,
            new_status=new_status,
            new_priority=new_priority,
            new_user_id=new_user_id
        )

        if not updated:
            return Response(success=False, message="No update applied.")

        return Response(success=True, message="Task updated successfully.")

    @performance_logger
    @enforce_types
    def delete_task(self, task: BaseTask) -> Response:
        success = self._task_repo.delete(task)
        if success:
            return Response(success=True, message="Task deleted successfully.")
        return Response(success=False, message="An error occurred while deleting the task.")

    # ------------------- Check Duplicate ------------------- #
    def is_duplicate_task(self, user_id: int, title: str, exclude_task_id: int = None) -> bool:
        query = self._task_repo.get_by_user_id(user_id)
        if exclude_task_id:
            query = [t for t in query if t.id != exclude_task_id]
        for task in query:
            if task.title.strip().lower() == title.strip().lower():
                return True
        return False