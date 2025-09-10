from typing import Optional, Union
from CommonLayer.dto.task_dto import TaskDTO
from DataAccessLayer.models.task import Task
from CommonLayer.enums.task_priority import TaskPriority
from CommonLayer.enums.task_status import TaskStatus


def _to_priority_enum(value: Union[str, TaskPriority, None]) -> Optional[TaskPriority]:
    if value is None:
        return None
    if isinstance(value, TaskPriority):
        return value
    if isinstance(value, str):
        try:
            # اگر مقدار دقیق enum.value باشه، مثل "medium"
            return TaskPriority(value)
        except ValueError:
            try:
                # اگر label داده باشیم، مثل "Medium"
                return TaskPriority[value.replace(" ", "_").upper()]
            except KeyError:
                return None
    return None


def _to_status_enum(value: Union[str, TaskStatus, None]) -> Optional[TaskStatus]:
    if value is None:
        return None
    if isinstance(value, TaskStatus):
        return value
    if isinstance(value, str):
        try:
            return TaskStatus(value)
        except ValueError:
            try:
                return TaskStatus[value.replace(" ", "_").upper()]
            except KeyError:
                return None
    return None

class TaskMapper:
    @staticmethod
    def to_entity(dto: TaskDTO) -> Task:
        kwargs = {
            "title": dto.title,
            "description": dto.description,
            "priority": _to_priority_enum(dto.priority),
            "status": _to_status_enum(dto.status),
            "user_id": dto.user_id
        }
        # حذف None ها مثلاً برای id
        kwargs = {k: v for k, v in kwargs.items() if v is not None}
        return Task(**kwargs)

    @staticmethod
    def to_dto(entity: Task) -> TaskDTO:
        return TaskDTO(
            id=getattr(entity, "id", None),
            title=entity.title,
            description=entity.description,
            priority=(entity.priority.value if isinstance(entity.priority, TaskPriority) else str(entity.priority)),
            status=(entity.status.value if isinstance(entity.status, TaskStatus) else str(entity.status)),
            user_id=getattr(entity, "user_id", None),
            user_username=(entity.user.username if getattr(entity, "user", None) else None)
        )