from CommonLayer.models.response import Response
from DataAccessLayer.repositories.task_repository import TaskRepository
from CommonLayer.enums.task_status import TaskStatus
from DataAccessLayer.models.task import Task
from CommonLayer.decorators.performance_logger import performance_logger
from CommonLayer.decorators.enforce_types import enforce_types
from CommonLayer.mappers.task_mapper import TaskMapper
from CommonLayer.enums.user_role import UserRole
from typing import List
import logging

logger = logging.getLogger(__name__)

class TaskService:
    def __init__(self, task_repo: TaskRepository):
        self._task_repo = task_repo

    @performance_logger
    @enforce_types
    def add_task(self, task: Task, current_user) -> Response:
        try:
            if current_user.role != UserRole:
                return Response(success=False, message="Only managers can and tasks for users.")

            created_task = self._task_repo.add(task)
            task_dto = TaskMapper.to_dto(created_task)
            logger.info(f"[TaskService] Task added successfully, task_id={created_task.id}")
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
            if tasks:
                task_dtos: List = [TaskMapper.to_dto(t) for t in tasks]
                logger.info(f"[TaskService] Retrieved {len(task_dtos)} tasks for user_id={user_id}")
                return Response(success=True, message=f"{len(task_dtos)} tasks retrieved.", data=task_dtos)

            logger.warning(f"[TaskService] No tasks found for user_id={user_id}")
            return Response(success=False, message="No tasks found for the specified user.")
        except Exception as e:
            logger.error(f"[TaskService] get_task_by_user_id error, user_id={user_id}, error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks by user.")

    @performance_logger
    @enforce_types
    def get_task_by_status(self, status: TaskStatus) -> Response:
        try:
            tasks = self._task_repo.get_by_status(status)
            if tasks:
                task_dtos: List = [TaskMapper.to_dto(t) for t in tasks]
                logger.info(f"[TaskService] Retrieved {len(task_dtos)} tasks with status={status}")
                return Response(success=True, message="Tasks retrieved successfully.", data=task_dtos)

            logger.warning(f"[TaskService] No tasks found with status={status}")
            return Response(success=False, message="No tasks found with the specified status.")
        except Exception as e:
            logger.error(f"[TaskService] get_task_by_status error, status={status}, error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks by status.")

    @performance_logger
    @enforce_types
    def delete_task(self, task: Task) -> Response:
        try:
            self._task_repo.delete(task)
            logger.info(f"[TaskService] Task deleted successfully, task_id={task.id}")
            return Response(success=True, message="Task deleted successfully.")
        except Exception as e:
            logger.error(f"[TaskService] delete_task error: {e}")
            return Response(success=False, message="An error occurred while deleting the task.")

    def get_all_tasks(self) -> Response:
        try:
            tasks = self._task_repo.get_all()
            if tasks:
                task_dtos = [TaskMapper.to_dto(t) for t in tasks]
                return Response(
                    success=True,
                    message=f"{len(task_dtos)} tasks retrieved.",
                    data=task_dtos
                )
            else:
                return Response(success=False,
                                message="No tasks found",
                                data=[])
        except Exception as e:
            logger.error(f"[TaskService] get_all_tasks error: {e}")
            return Response(
                success=False,
                message="An error occurred while retrieving tasks.",
                data=[]
            )