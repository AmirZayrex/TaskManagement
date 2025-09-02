from DataAccessLayer.models.task import Task
from CommonLayer.dto.task_dto import TaskDTO
from typing import List
class TaskMapper:
    @staticmethod
    def to_dto(task: Task) -> TaskDTO:
        return TaskDTO(
            id=task.id,
            title=task.title,
            status=task.status,
            priority=task.priority,
            user_id=task.user_id)

    @staticmethod
    def to_dto_list(tasks: List[Task]) -> list[TaskDTO]:
        return [TaskMapper.to_dto(t) for t in tasks]
