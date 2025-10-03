from typing import Optional, Tuple, Union
import logging

from CommonLayer.enums.task_priority import TaskPriority
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.user_role import UserRole
from CommonLayer.models.response import Response
from CommonLayer.decorators.performance_logger import performance_logger
from CommonLayer.decorators.enforce_types import enforce_types
from CommonLayer.mappers.task_mapper import TaskMapper
from DataAccessLayer.models.task import Task
from CommonLayer.dto.task_dto import TaskDTO

logger = logging.getLogger(__name__)


class TaskService:
    def __init__(self, task_repo):
        self._task_repo = task_repo

    # ------------------- Add Task ------------------- #
    @performance_logger
    @enforce_types
    def add_task(self, task: Task, current_user) -> Response:
        if current_user.role != UserRole.MANAGER:
            return Response(success=False, message="Only managers can add tasks for users.")

        if task.user_id == current_user.id:
            return Response(success=False, message="You can not assign task to yourself.")

        if self.is_duplicate_task(task.user_id, task.title):
            return Response(success=False, message="A task with this title already exists for this user.")

        try:
            created_task = self._task_repo.add(task)
            task_dto = TaskMapper.to_dto(created_task)
            logger.info(
                f"[TaskService] Task added successfully, task_id={created_task.id}, by_user={current_user.username}"
            )
            return Response(success=True, message="Task added successfully.", data=task_dto)
        except Exception as e:
            logger.error(f"[TaskService] add_task error: {e}")
            return Response(success=False, message="An error occurred while adding the task.")

    # ------------------- Update Task ------------------- #
    @performance_logger
    @enforce_types
    def update_task(
        self,
        task_id: int,
        current_user,
        new_title: Optional[str] = None,
        new_description: Optional[str] = None,
        new_status: Optional[Union[TaskStatus, str]] = None,
        new_priority: Optional[Union[TaskPriority, str]] = None,
        new_user_id: Optional[int] = None
    ) -> Response:
        try:
            task = self._task_repo.get_by_id(task_id)
            if not task:
                return Response(success=False, message="Task not found.")

            err_resp, normalized_title, normalized_description, normalized_status, normalized_priority = \
                self._validate_and_normalize_inputs(new_title, new_description, new_status, new_priority)
            if err_resp:
                return err_resp

            # ------------------- Duplicate check for title ------------------- #
            if normalized_title and self.is_duplicate_task(task.user_id, normalized_title, exclude_task_id=task_id):
                return Response(success=False, message="A task with this title already exists for this user.")

            # ------------------- Role-based rules ------------------- #
            if current_user.role == UserRole.DEFAULT_USER:
                if normalized_status:
                    if task.status == TaskStatus.TODO and normalized_status != TaskStatus.IN_PROGRESS:
                        return Response(success=False, message="You can only move task to In Progress.")
                    if task.status == TaskStatus.IN_PROGRESS and normalized_status != TaskStatus.REQUEST_DONE:
                        return Response(success=False, message="You can only request task to be done.")
                    if task.status in [TaskStatus.REQUEST_DONE, TaskStatus.DONE]:
                        return Response(success=False, message="You cannot update this task anymore.")

                if any([normalized_title, normalized_description, new_user_id, normalized_priority]):
                    return Response(success=False, message="You are not allowed to update task details.")

            elif current_user.role == UserRole.MANAGER:
                if new_user_id is not None and new_user_id == current_user.id:
                    return Response(success=False, message="You can not assign task to yourself.")

                if normalized_status:
                    if task.status == TaskStatus.REQUEST_DONE and normalized_status != TaskStatus.DONE:
                        return Response(success=False, message="Manager can only approve task to Done.")
                    if task.status != TaskStatus.REQUEST_DONE and normalized_status == TaskStatus.DONE:
                        return Response(success=False, message="Task must be requested done first.")

            # ------------------- Apply Update ------------------- #
            updated = self._task_repo.update_task_information(
                task_id=task_id,
                new_title=normalized_title,
                new_description=normalized_description,
                new_status=normalized_status,
                new_priority=normalized_priority,
                new_user_id=new_user_id
            )

            if not updated:
                logger.warning(f"[TaskService] No changes applied for task_id={task_id}")
                return Response(success=False, message="No update applied.")

            logger.info(f"[TaskService] Task updated successfully, task_id={task_id}")
            return Response(success=True, message="Task updated successfully.")

        except Exception as e:
            logger.error(f"[TaskService] update_task error: {e}")
            return Response(success=False, message="An error occurred while updating task.")

    # ------------------- Delete Task ------------------- #
    # def delete_task(self, task: TaskDTO, current_user) -> Response:
    #     if current_user.role != UserRole.MANAGER:
    #         return Response(success=False, message="Only managers can delete tasks.")
    #     try:
    #         entity = self._task_repo.get_by_id(task.id)
    #         if not entity:
    #             return Response(success=False, message="Task not found.")
    #
    #         self._task_repo.delete(entity)
    #         logger.info(f"[TaskService] Task deleted successfully, task_id={task.id}")
    #         return Response(success=True, message="Task deleted successfully.")
    #     except Exception as e:
    #         logger.error(f"[TaskService] delete_task error: {e}")
    #         return Response(success=False, message="An error occurred while deleting the task.")

    @performance_logger
    def delete_task(self, task_id: int, current_user) -> Response:
        if current_user.role != UserRole.MANAGER:
            return Response(success=False, message="Only managers can delete tasks.")
        try:
            # پیدا کردن Task اصلی در دیتابیس
            entity = self._task_repo.get_by_id(task_id)
            if not entity:
                return Response(success=False, message="Task not found.")

            # حذف Task
            self._task_repo.delete(entity)
            logger.info(f"[TaskService] Task deleted successfully, task_id={task_id}")
            return Response(success=True, message="Task deleted successfully.")
        except Exception as e:
            logger.error(f"[TaskService] delete_task error: {e}")
            return Response(success=False, message="An error occurred while deleting the task.")
    # ------------------- Get Single Task ------------------- #
    @performance_logger
    @enforce_types
    def get_task_by_task_id(self, task_id: int) -> Response:
        try:
            task = self._task_repo.get_by_id(task_id)
            if task:
                return Response(success=True, message="Task retrieved successfully.", data=TaskMapper.to_dto(task))
            return Response(success=False, message="Task not found.")
        except Exception as e:
            logger.error(f"[TaskService] get_task_by_task_id error: {e}")
            return Response(success=False, message="An error occurred while retrieving the task.")

    # ------------------- Get Tasks By User ------------------- #
    @performance_logger
    @enforce_types
    def get_task_by_user_id(self, user_id: int) -> Response:
        try:
            tasks = self._task_repo.get_by_user_id(user_id)
            task_dtos = [TaskMapper.to_dto(t) for t in tasks] if tasks else []
            return Response(
                success=bool(task_dtos),
                message=f"{len(task_dtos)} tasks retrieved." if task_dtos else "No tasks found.",
                data=task_dtos
            )
        except Exception as e:
            logger.error(f"[TaskService] get_task_by_user_id error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks by user.", data=[])

    # ------------------- Get Tasks By Status ------------------- #
    @performance_logger
    @enforce_types
    def get_task_by_status(self, status: TaskStatus) -> Response:
        try:
            tasks = self._task_repo.get_by_status(status)
            task_dtos = [TaskMapper.to_dto(t) for t in tasks] if tasks else []
            return Response(
                success=bool(task_dtos),
                message=f"{len(task_dtos)} tasks retrieved." if task_dtos else "No tasks found.",
                data=task_dtos
            )
        except Exception as e:
            logger.error(f"[TaskService] get_task_by_status error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks by status.", data=[])

    # ------------------- Get Tasks By Role ------------------- #
    @performance_logger
    @enforce_types
    def get_tasks(self, current_user) -> Response:
        """
        Get tasks based on user role:
        - Manager -> all tasks
        - DefaultUser -> only their own tasks
        """
        try:
            # ✅ همه task ها با user_id موجود
            if current_user.role == UserRole.MANAGER:
                tasks = self._task_repo.get_all()  # فقط Task ها، Mapper فیلد username را پر می‌کند
            else:
                tasks = self._task_repo.get_by_user_id(current_user.id)

            task_dtos = [TaskMapper.to_dto(t) for t in tasks] if tasks else []

            return Response(
                success=True,
                message=f"{len(task_dtos)} tasks retrieved.",
                data=task_dtos
            )
        except Exception as e:
            logger.error(f"[TaskService] get_tasks error: {e}")
            return Response(success=False, message="An error occurred while retrieving tasks.", data=[])

    # ------------------- Duplicate Check ------------------- #
    def is_duplicate_task(self, user_id: int, title: str, exclude_task_id: int = None) -> bool:
        try:
            tasks = self._task_repo.get_by_user_id(user_id)
            if exclude_task_id:
                tasks = [t for t in tasks if t.id != exclude_task_id]
            for t in tasks:
                if t.title.strip().lower() == title.strip().lower():
                    return True
            return False
        except Exception as e:
            logger.error(f"[TaskService] is_duplicate_task error: {e}")
            raise

    # ------------------- Helpers ------------------- #
    def _validate_and_normalize_inputs(
        self,
        new_title: Optional[str] = None,
        new_description: Optional[str] = None,
        new_status: Optional[Union[TaskStatus, str]] = None,
        new_priority: Optional[Union[TaskPriority, str]] = None
    ) -> Tuple[Optional[Response], Optional[str], Optional[str], Optional[TaskStatus], Optional[TaskPriority]]:

        validated_title: Optional[str] = None
        validated_description: Optional[str] = None
        normalize_status: Optional[TaskStatus] = None
        normalize_priority: Optional[TaskPriority] = None

        # Title
        if new_title is not None:
            if not isinstance(new_title, str) or not new_title.strip():
                return Response(success=False, message="Invalid title"), None, None, None, None
            validated_title = new_title.strip()

        # Description
        if new_description is not None:
            if not isinstance(new_description, str) or not new_description.strip():
                return Response(success=False, message="Invalid description"), None, None, None, None
            validated_description = new_description.strip()

        # Status
        if new_status is not None:
            if isinstance(new_status, TaskStatus):
                normalize_status = new_status
            else:
                try:
                    normalize_status = TaskStatus(new_status)
                except Exception:
                    return Response(success=False, message=f"Invalid status: {new_status}"), None, None, None, None

        # Priority
        if new_priority is not None:
            if isinstance(new_priority, TaskPriority):
                normalize_priority = new_priority
            else:
                try:
                    normalize_priority = TaskPriority(new_priority)
                except Exception:
                    return Response(success=False, message=f"Invalid priority: {new_priority}"), None, None, None, None

        return None, validated_title, validated_description, normalize_status, normalize_priority