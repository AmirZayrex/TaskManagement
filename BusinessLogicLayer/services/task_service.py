from typing import List, Optional
import logging

from CommonLayer.enums.task_priority import TaskPriority
from CommonLayer.models.response import Response
from CommonLayer.decorators.performance_logger import performance_logger
from CommonLayer.decorators.enforce_types import enforce_types
from CommonLayer.mappers.task_mapper import TaskMapper
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.user_role import UserRole
# from DataAccessLayer.repositories.task_repository import TaskRepository
from DataAccessLayer.models.task import Task
logger = logging.getLogger(__name__)


class TaskService:
    def __init__(self, task_repo):
        self._task_repo = task_repo

    @performance_logger
    @enforce_types
    def add_task(self, task: Task, current_user) -> Response:
        """Add a new task (only MANAGER can add tasks for users)."""

        if current_user.role != UserRole.MANAGER:
            return Response(success=False, message="Only managers can add tasks for users.")

        if self.is_duplicate_task(task.user_id, task.title):
            return Response(success=False, message="A task with this title already exist for this user.")

        try:
            created_task = self._task_repo.add(task)

            task_dto = TaskMapper.to_dto(created_task)

            logger.info(
                f"[TaskService] Task added successfully, "
                f"task_id={created_task.id}, by_user={current_user.username}"
            )

            return Response(success=True, message="Task added successfully.", data=task_dto)

        except Exception as e:
            logger.error(f"[TaskService] Add task error: {e}")
            return Response(success=False, message="An error occurred while adding the task.")

    @performance_logger
    @enforce_types
    def get_task_by_task_id(self, task_id: int) -> Response:
        try:
            task = self._task_repo.get_by_id(task_id)
            if task:
                task_dto = TaskMapper.to_dto(task)
                logger.info(f"[TaskService] Task retrieved successfully, task_id={task_id}")
                return Response(success=True, message="Task retrieved successfully.", data=task_dto)

            logger.warning(f"[TaskService] Task not found, task_id={task_id}")
            return Response(success=False, message="Task not found.")

        except Exception as e:
            logger.error(f"[TaskService] get_task_by_task_id error: {e}")
            return Response(success=False, message="An error occurred while retrieving the task.")

    @performance_logger
    @enforce_types
    def get_task_by_user_id(self, user_id: int) -> Response:
        try:
            tasks = self._task_repo.get_by_user_id(user_id)
            task_dtos: List = [TaskMapper.to_dto(t) for t in tasks] if tasks else []
            if task_dtos:
                logger.info(f"[TaskService] Retrieved {len(task_dtos)} tasks for user_id={user_id}")
                return Response(success=True, message=f"{len(task_dtos)} tasks retrieved.", data=task_dtos)

            logger.warning(f"[TaskService] No tasks found for user_id={user_id}")
            return Response(success=False, message="No tasks found for the specified user.", data=[])

        except Exception as e:
            logger.error(f"[TaskService] get_task_by_user_id error, user_id={user_id}, error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks by user.", data=[])

    @performance_logger
    @enforce_types
    def get_task_by_status(self, status: TaskStatus) -> Response:
        try:
            tasks = self._task_repo.get_by_status(status)
            task_dtos: List = [TaskMapper.to_dto(t) for t in tasks] if tasks else []
            if task_dtos:
                logger.info(f"[TaskService] Retrieved {len(task_dtos)} tasks with status={status}")
                return Response(success=True, message="Tasks retrieved successfully.", data=task_dtos)

            logger.warning(f"[TaskService] No tasks found with status={status}")
            return Response(success=False, message="No tasks found with the specified status.", data=[])

        except Exception as e:
            logger.error(f"[TaskService] get_task_by_status error, status={status}, error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks by status.", data=[])

    @performance_logger
    @enforce_types
    def get_all_tasks(self) -> Response:
        try:
            tasks = self._task_repo.get_all()
            task_dtos = [TaskMapper.to_dto(t) for t in tasks] if tasks else []
            message = f"{len(task_dtos)} tasks retrieved." if task_dtos else "No tasks found."
            return Response(success=bool(task_dtos), message=message, data=task_dtos)
        except Exception as e:
            logger.error(f"[TaskService] get_all_tasks error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks.", data=[])

    @performance_logger
    @enforce_types
    def delete_task(self, task: Task, current_user) -> Response:
        try:
            if current_user.role != UserRole.MANAGER:
                return Response(success=False, message="Only managers can delete tasks.")

            self._task_repo.delete(task)
            logger.info(f"[TaskService] Task deleted successfully, task_id={task.id}")
            return Response(success=True, message="Task deleted successfully.")
        except Exception as e:
            logger.error(f"[TaskService] delete_task error: {e}")
            return Response(success=False, message="An error occurred while deleting the task.")

    @performance_logger
    @enforce_types
    def update_task(
            self,
            task_id: int,
            current_user,
            new_title: Optional[str] = None,
            new_description: Optional[str] = None,
            new_status: Optional[TaskStatus] = None,
            new_priority: Optional[TaskPriority] = None,
            new_user_id: Optional[int] = None
    ) -> Response:
        try:
            task = self._task_repo.get_by_id(task_id)
            if not task:
                logger.warning(f"[TaskService] Task not found, task_id={task_id}")
                return Response(success=False, message="Task not found.")

            if current_user.role == UserRole.DEFAULT_USER:
                if new_status:
                    if task.status == TaskStatus.TODO and new_status != TaskStatus.IN_PROGRESS:
                        return Response(success=False, message="You can only move task to In Progress.")
                    if task.status == TaskStatus.IN_PROGRESS and new_status != TaskStatus.REQUEST_DONE:
                        return Response(success=False, message="You can only request task to be done.")
                    if task.status in [TaskStatus.REQUEST_DONE, TaskStatus.DONE]:
                        return Response(success=False, message="You cannot update this task anymore.")

                # کاربر عادی اجازه تغییر Title/Description/User رو نداره
                if any([new_title, new_description, new_user_id]):
                    return Response(success=False, message="You are not allowed to update task details.")

            elif current_user.role == UserRole.MANAGER:
                if new_status:
                    # مدیر فقط می‌تواند REQUEST_DONE → DONE را تغییر دهد
                    if task.status == TaskStatus.REQUEST_DONE and new_status != TaskStatus.DONE:
                        return Response(success=False, message="Manager can only approve task to Done.")
                    # در بقیه حالت‌ها اگر خواست به وضعیت‌های دیگه تغییر بده، ممنوع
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
                logger.warning(f"[TaskService] No update applied, task_id={task_id}")
                return Response(success=False, message="No update applied.")

            logger.info(f"[TaskService] Task updated successfully, task_id={task_id}")
            return Response(success=True, message="Task updated successfully.")

        except Exception as e:
            logger.error(f"[TaskService] update_task error: {e}")
            return Response(success=False, message="An error occurred while updating task.")


    # ------------------- Check Duplicate ------------------- #
    def is_duplicate_task(self, user_id: int, title: str, exclude_task_id: int = None) -> bool:
        """
        بررسی می‌کند که آیا برای کاربر مشخص، تاسکی با این عنوان وجود دارد یا نه.
        اگر exclude_task_id مشخص شود، آن تسک در بررسی لحاظ نمی‌شود (برای Update)
        """
        try:
            query = self._task_repo.get_by_user_id(user_id)
            if exclude_task_id:
                query = [t for t in query if t.id != exclude_task_id]

            for task in query:
                if task.title.strip().lower() == title.strip().lower():
                    return True
            return False
        except Exception as e:
            raise e