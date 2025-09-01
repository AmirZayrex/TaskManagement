from CommonLayer.models.response import Response
from DataAccessLayer.repositories.task_repository import TaskRepository
from CommonLayer.enums.task_status import TaskStatus
from DataAccessLayer.models.task import Task
import logging

logger = logging.getLogger(__name__)

# TODO Write and add performance_logger and enforce_types decorators to this methods

class TaskService:
    def __init__(self, task_repo: TaskRepository):
        self._task_repo = task_repo

    def add_task(self, task: Task) -> Response:
        try:
            created_task = self._task_repo.add_task(task)
            if created_task:
                logger.info(f"[TaskService] task added successfully task = {created_task}")
                return Response(success=True, message="Task added successfully", data=created_task)

            logger.warning(f"[TaskService] Failed to add task = {created_task}")
            return Response(success=False, message="Failed to add task.")

        except Exception as e:
            logger.error(f"[TaskService] Add task Error: {e}")
            return Response(success=False, message="An error occurred while adding task.")

    def get_task_by_task_id(self, task_id: int) -> Response:
        try:
            task = self._task_repo.get_task_by_task_id(task_id)
            if task:
                logger.info(f"[TaskService] get_task_by_task_id successfully, task_id = {task_id}")
                return Response(success=True, message="Get task successfully.", data=task)

            logger.warning(f"[TaskService] task not found, task_id = {task_id}")
            return Response(success=False, message="Task not found!")

        except Exception as e:
            logger.error(f"[TaskService] get_task_by_task_id Error: {e}")
            return Response(success=False, message="An error occurred while getting task with id.")

    def get_task_by_user_id(self, user_id: int) -> Response:
        try:
            tasks = self._task_repo.get_task_by_user_id(user_id)
            if tasks:
                logger.info(f"[TaskService] get_task_by_user_id successfully, task_id = {user_id}")
                return Response(success=True, message="Get task successfully.", data=tasks)

            logger.warning(f"[TaskService] task not found, user_id = {user_id}")
            return Response(success=False, message="Task not found")

        except Exception as e:
            logger.error(f"[TaskService] get_task_by_user_id Error, user_id = {user_id}, Error: {e}")
            return Response(success=False, message="An error occurred while getting task by user id")

    def get_task_by_status(self, status: TaskStatus) -> Response:
        try:
            tasks = self._task_repo.get_task_by_status(status)
            if tasks:
                logger.info(f"[TaskService] get_task_by_status successfully, task_status = {status}")
                return Response(success=True, message="Get tasks successfully.")

            logger.warning(f"[TaskService] task not found, task_status = {status}")
            return Response(success=False, message="Task not found.")

        except Exception as e:
            logger.error(f"[TaskService] get_task_by_status error, task_status = {status}, Error: {e}")
            return Response(success=False, message="An error occurred while getting task by status.")

    def delete_task(self, task: Task) -> Response:
        try:
            delete_successful = self._task_repo.delete_task(task)
            if delete_successful:
                logger.info(f"[TaskService] Task deleted successfully")
                return Response(success=False, message="Task deleted successfully.")

            logger.warning("[TaskService] Delete Failed.")
            return Response(success=False, message="Delete failed")

        except Exception as e:
            logger.error(f"[TaskService] delete_task error: {e}")
            return Response(success=False, message="An error occurred while delete task.")
