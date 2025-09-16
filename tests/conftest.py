import pytest
from DataAccessLayer.models.task import Task  # مدل واقعی Task
from DataAccessLayer.models.user import User
from tests.helpers.mock import FakeTaskRepo
from BusinessLogicLayer.services.task_service import TaskService
from CommonLayer.enums.user_role import UserRole
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority

@pytest.fixture
def task_repo():
    return FakeTaskRepo()

@pytest.fixture
def task_service(task_repo):
    return TaskService(task_repo)

@pytest.fixture
def manager_user():
    return User(id=1, username="manager1", role=UserRole.MANAGER)

@pytest.fixture
def normal_user():
    return User(id=2, username="guest", role=UserRole.DEFAULT_USER)

@pytest.fixture
def sample_task():
    """نمونه Task واقعی مطابق مدل دیتابیس"""
    return Task(
        title="Test Task",
        description="Task description",  # نه desc
        status=TaskStatus.TODO,
        priority=TaskPriority.MEDIUM,
        user_id=1
    )

@pytest.fixture
def current_user(request, normal_user, manager_user):
    if request.param == "DEFAULT_USER":
        return normal_user
    elif request.param == "MANAGER":
        return manager_user
    else:
        raise ValueError(f"Unknown user role: {request.param}")