import pytest
from CommonLayer.enums.task_status import TaskStatus

def test_add_task_normal_user(task_service, normal_user, sample_task, task_repo):
    res = task_service.add_task(sample_task, normal_user)
    assert res.success is False
    assert "only managers" in res.message.lower()
    assert task_repo.list_all() == []


def test_add_task_manager(task_service, manager_user, sample_task, task_repo):
    res = task_service.add_task(sample_task, manager_user)
    assert res.success is True
    assert "task added" in res.message.lower()
    assert task_repo.list_all()[0].title == "Test Task"

def test_delete_task_normal_user(task_service, normal_user, manager_user, sample_task, task_repo):
    task_service.add_task(sample_task, manager_user)
    saved_task = task_repo.list_all()[0]

    res = task_service.delete_task(saved_task, normal_user)
    assert res.success is False
    assert "manager" in res.message.lower()
    assert len(task_repo.list_all()) == 1

def test_delete_task_manager(task_service, manager_user, sample_task, task_repo):
    task_service.add_task(sample_task, manager_user)
    saved_task = task_repo.list_all()[0]

    res = task_service.delete_task(saved_task, manager_user)
    assert res.success is True
    assert "deleted" in res.message.lower()
    assert task_repo.list_all() == []


@pytest.mark.parametrize(
    "initial_status, new_status, current_user, expected_success, expected_msg_contains",
    [
        (TaskStatus.TODO, TaskStatus.IN_PROGRESS, "DEFAULT_USER", True, "updated successfully"),
        (TaskStatus.IN_PROGRESS, TaskStatus.REQUEST_DONE, "DEFAULT_USER", True, "updated successfully"),
        (TaskStatus.REQUEST_DONE, TaskStatus.DONE, "DEFAULT_USER", False, "cannot update"),
        (TaskStatus.REQUEST_DONE, TaskStatus.DONE, "MANAGER", True, "updated successfully"),
        (TaskStatus.TODO, TaskStatus.DONE, "MANAGER", False, "requested done first")
    ],
    indirect=["current_user"]
)
@pytest.mark.usefixtures("task_service", "task_repo", "sample_task")
def test_update_task_status_flow(task_service, task_repo, current_user, initial_status, new_status, expected_success,
                                 expected_msg_contains, manager_user, sample_task):
    sample_task.status = initial_status
    task_service.add_task(sample_task, manager_user)  # اضافه کردن تسک با مدیر

    saved_task = task_repo.list_all()[0]

    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=current_user,
        new_status=new_status
    )

    assert res.success == expected_success
    assert expected_msg_contains.lower() in res.message.lower()

    if res.success:
        updated_task = task_repo.list_all()[0]
        assert updated_task.status == new_status
