# tests/conftest.py
import pytest
from BusinessLogicLayer.services.task_service import TaskService
from BusinessLogicLayer.services.user_service import UserService
from tests.helpers.mock import FakeTaskRepo, FakeUserRepo
from DataAccessLayer.models.task import Task
from DataAccessLayer.models.user import User
from CommonLayer.enums.user_role import UserRole
from CommonLayer.enums.task_status import TaskStatus
from CommonLayer.enums.task_priority import TaskPriority


# Fake repository fixture
@pytest.fixture
def task_repo():
    return FakeTaskRepo()


# TaskService fixture
@pytest.fixture
def task_service(task_repo):
    return TaskService(task_repo)


@pytest.fixture
def manager_user():
    return User(
        username="manager1",
        role=UserRole.MANAGER,
        id=1,
        first_name="Manager",
        last_name="User"
    )


@pytest.fixture
def normal_user():
    return User(
        username="user1",
        role=UserRole.DEFAULT_USER,
        id=2,
        first_name="Normal",
        last_name="User"
    )


# Parameterized current_user
@pytest.fixture
def current_user(request, normal_user, manager_user):
    if not hasattr(request, "param"):
        return normal_user  # fallback
    if request.param == "DEFAULT_USER":
        return normal_user
    elif request.param == "MANAGER":
        return manager_user
    else:
        raise ValueError(f"Unknown user type: {request.param}")


# Sample task fixture
@pytest.fixture
def sample_task():
    return Task(
        title="Test Task",
        description="This is a test task",
        status=TaskStatus.TODO,
        priority=TaskPriority.MEDIUM,
        user_id=None
    )


@pytest.fixture
def saved_task(task_repo, task_service, sample_task, normal_user, manager_user):
    sample_task.user_id = normal_user.id
    task_service.add_task(sample_task, manager_user)
    tasks = task_repo.list_all()
    if not tasks:
        raise Exception("Task could not be added. Check add_task logic.")
    return tasks[0]

@pytest.fixture
def user_repo():
    return FakeUserRepo()

@pytest.fixture
def user_service(user_repo):
    return UserService(user_repo)

@pytest.fixture
def sample_user():
    return User(
        id=20,
        first_name="Test",
        last_name="User",
        username="testuser",
        password="",
        role=UserRole.DEFAULT_USER
    )

@pytest.fixture
def saved_user(user_repo, sample_user):
    user_repo.seed([sample_user])
    return sample_user

@pytest.fixture
def user_with_password(user_repo):
    user = User(
        id=52,
        first_name="Amir",
        last_name="Zayrex",
        username="zayrex1",
        password="zayrex2",
        role=UserRole.DEFAULT_USER
    )
    user_repo.seed([user])
    return user