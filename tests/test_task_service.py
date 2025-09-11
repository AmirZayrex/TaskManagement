import pytest
from BusinessLogicLayer.services.task_service import TaskService
from tests.helpers.fake_task_repo import FakeRepository, FakeTask

# ---------------------- Fixture ---------------------- #
def test_is_duplicate_task_when_unique(task_service):
    """باید False بده وقتی عنوان جدید باشه"""
    result = task_service.is_duplicate_task(user_id=10, title="Go Running")
    assert result is False

fake_repo = FakeRepository(tasks=[
    FakeTask(id=1, title="Learn Python", user_id=10),
    FakeTask(id=2, title="Buy Milk", user_id=10),
    FakeTask(id=3, title="Learn Python", user_id=20),
])

@pytest.fixture
def task_service():
    service = TaskService(task_repo=fake_repo)
    return service


# ---------------------- Tests ---------------------- #
def test_is_duplicate_task_when_duplicate(task_service):
    """باید True بده وقتی عنوان تکراری باشه"""
    result = task_service.is_duplicate_task(user_id=10, title="Learn Python")
    assert result is True


def test_is_duplicate_task_with_different_user(task_service):
    """باید False بده وقتی همون عنوان برای کاربر دیگه باشه"""
    result = task_service.is_duplicate_task(user_id=20, title="Buy Milk")
    assert result is False