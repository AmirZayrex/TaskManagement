import pytest
from CommonLayer.enums.user_role import UserRole
from CommonLayer.models.response import Response
from tests.helpers.simple_models import Task, User
from tests.helpers.mock import FakeTaskRepo
from tests.helpers.testable_task_service import ServiceForTest
from CommonLayer.enums.task_status import TaskStatus

# ------------------- تست add_task ------------------- #
def test_add_task_manager_can_add():
    repo = FakeTaskRepo()
    service = ServiceForTest(task_repo=repo)
    task = Task(id=None, user_id=1, title="New Task", description="desc")
    manager = User(username="manager1", role=UserRole.MANAGER)

    response: Response = service.add_task(task, manager)

    assert response.success is True
    assert response.message == "Task added successfully."
    assert response.data.id == 1

def test_add_task_non_manager_cannot_add():
    repo = FakeTaskRepo()
    service = ServiceForTest(task_repo=repo)
    task = Task(id=None, user_id=1, title="New Task", description="desc")
    user = User(username="user1", role=UserRole.DEFAULT_USER)

    response: Response = service.add_task(task, user)

    assert response.success is False
    assert response.message == "Only managers can add tasks for users."

# ------------------- تست update_task ------------------- #
def test_update_task_status_by_user():
    repo = FakeTaskRepo()
    service = ServiceForTest(task_repo=repo)
    task = Task(id=None, user_id=1, title="Task1", description="desc")
    repo.add(task)

    user = User(username="user1", role=UserRole.DEFAULT_USER)

    # کاربر عادی می‌تواند وضعیت را از TODO → IN_PROGRESS تغییر دهد
    response = service.update_task(task_id=1, current_user=user, new_status=TaskStatus.IN_PROGRESS)
    assert response.success is True
    assert repo.get_by_id(1).status == TaskStatus.IN_PROGRESS

def test_update_task_status_by_manager():
    repo = FakeTaskRepo()
    service = ServiceForTest(task_repo=repo)
    task = Task(id=None, user_id=1, title="Task2", description="desc", status=TaskStatus.REQUEST_DONE)
    repo.add(task)

    manager = User(username="manager1", role=UserRole.MANAGER)

    response = service.update_task(task_id=1, current_user=manager, new_status=TaskStatus.DONE)
    assert response.success is True
    assert repo.get_by_id(1).status == TaskStatus.DONE