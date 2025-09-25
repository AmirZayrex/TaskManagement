import pytest
from CommonLayer.enums.task_priority import TaskPriority
from CommonLayer.enums.task_status import TaskStatus
from DataAccessLayer.models.task import Task
from DataAccessLayer.models.user import User
from CommonLayer.enums.user_role import UserRole
# ---------- تست افزودن تسک ----------
def test_add_task_by_normal_user(task_service, normal_user, sample_task, task_repo):
    res = task_service.add_task(sample_task, normal_user)
    assert res.success is False
    assert "only managers" in res.message.lower()
    assert task_repo.list_all() == []

def test_add_task_by_manager(task_service, manager_user, sample_task, task_repo):
    res = task_service.add_task(sample_task, manager_user)
    assert res.success is True
    assert "task added" in res.message.lower()
    assert task_repo.list_all()[0].title == "Test Task"

# ---------- تست حذف تسک ----------
def test_delete_task_normal_user(task_service, normal_user, saved_task, task_repo):
    res = task_service.delete_task(saved_task, normal_user)
    assert res.success is False
    assert "manager" in res.message.lower()
    assert len(task_repo.list_all()) == 1

def test_delete_task_manager(task_service, manager_user, saved_task, task_repo):
    res = task_service.delete_task(saved_task, manager_user)
    assert res.success is True
    assert "deleted" in res.message.lower()
    assert task_repo.list_all() == []

# ---------- تست تغییر وضعیت ----------
@pytest.mark.parametrize(
    "initial_status, new_status, current_user, expected_success, expected_msg_contains",
    [
        (TaskStatus.TODO, TaskStatus.IN_PROGRESS, "DEFAULT_USER", True, "updated successfully"),
        (TaskStatus.IN_PROGRESS, TaskStatus.REQUEST_DONE, "DEFAULT_USER", True, "updated successfully"),
        (TaskStatus.REQUEST_DONE, TaskStatus.DONE, "DEFAULT_USER", False, "cannot update"),
        (TaskStatus.REQUEST_DONE, TaskStatus.DONE, "MANAGER", True, "updated successfully"),
        (TaskStatus.TODO, TaskStatus.DONE, "MANAGER", False, "must be requested done"),
    ],
    indirect=["current_user"]
)
def test_update_task_status_flow(sample_task, task_service, task_repo, current_user,
                                 initial_status, new_status, expected_success, expected_msg_contains, saved_task):
    saved_task.status = initial_status
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=current_user,
        new_status=new_status
    )
    assert res.success == expected_success
    assert expected_msg_contains.lower() in res.message.lower()
    if res.success:
        updated_task = task_repo.get_by_id(saved_task.id)
        assert updated_task.status == new_status

# ---------- تست تغییر اولویت ----------
@pytest.mark.parametrize(
    "initial_priority, new_priority, current_user, expected_success, expected_msg_contains",
    [
        (TaskPriority.LOW, TaskPriority.MEDIUM, "DEFAULT_USER", False, "not allowed"),
        (TaskPriority.LOW, TaskPriority.HIGH, "MANAGER", True, "updated successfully"),
    ],
    indirect=["current_user"]
)
def test_update_task_priority_flow(sample_task, task_service, task_repo, current_user,
                                   initial_priority, new_priority, expected_success, expected_msg_contains, saved_task):
    saved_task.priority = initial_priority
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=current_user,
        new_priority=new_priority
    )
    assert res.success == expected_success
    assert expected_msg_contains.lower() in res.message.lower()
    if res.success:
        updated_task = task_repo.get_by_id(saved_task.id)
        assert updated_task.priority == new_priority

def test_update_task_priority_invalid(task_service, saved_task, manager_user):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_priority="Invalid"
    )
    assert res.success is False
    assert "invalid priority" in res.message.lower()

# ---------- تست تغییر جزئیات ----------
def test_update_task_details_by_manager(task_service, saved_task, manager_user, task_repo):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_title="New Title",
        new_description="New Description",
        new_priority=TaskPriority.HIGH
    )
    assert res.success is True
    updated_task = task_repo.get_by_id(saved_task.id)
    assert updated_task.title == "New Title"
    assert updated_task.description == "New Description"
    assert updated_task.priority == TaskPriority.HIGH

def test_update_task_details_by_default_user_forbidden(task_service, normal_user, saved_task):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=normal_user,
        new_title="Hacked",
        new_priority=TaskPriority.HIGH
    )
    assert res.success is False
    assert "not allowed" in res.message.lower()

def test_update_task_title_empty_by_manager(task_service, saved_task, manager_user):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_title=""
    )
    assert res.success is False
    assert "invalid title" in res.message.lower()

def test_update_task_description_white_space_by_manager(task_service, saved_task, manager_user):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_description=" "
    )
    assert res.success is False
    assert "invalid description" in res.message.lower()

# ---------- تست وضعیت None یا Invalid ----------
def test_update_status_none_by_manager(task_service, saved_task, manager_user):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_status=None
    )
    assert res.success is True

def test_update_status_invalid_by_manager(task_service, saved_task, manager_user):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_status="Invalid"
    )
    assert res.success is False
    assert "invalid status" in res.message.lower()

def test_update_status_str_by_manager(task_service, saved_task, manager_user):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_status="in_progress"
    )
    assert res.success is True
    assert "updated successfully" in res.message.lower()

def test_update_priority_none_by_manager(task_service, saved_task, manager_user):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_priority=None
    )
    assert res.success is True
    assert "updated successfully" in res.message.lower()

# ---------- تست اختصاص تسک ----------
def test_update_task_assignee_by_manager(task_service, saved_task, manager_user, task_repo):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_user_id=999
    )
    assert res.success is True
    updated_task = task_repo.get_by_id(saved_task.id)
    assert updated_task.user_id == 999

def test_update_task_assignee_by_default_user_forbidden(task_service, normal_user, saved_task):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=normal_user,
        new_user_id=999
    )
    assert res.success is False
    assert "not allowed" in res.message.lower()

def test_add_task_by_manager_assignee_to_self(task_service, manager_user, sample_task):
    sample_task.user_id = manager_user.id
    res = task_service.add_task(sample_task, manager_user)
    assert res.success is False
    assert "you can not" in res.message.lower()

def test_update_task_by_manager_assignee_to_self(task_service, manager_user, saved_task):
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_user_id=manager_user.id
    )
    assert res.success is False
    assert "you can not" in res.message.lower()

# ---------- تست تسک‌های غیر موجود و duplicate ----------
def test_update_non_existing_task(task_service, manager_user):
    res = task_service.update_task(
        task_id=999,
        current_user=manager_user,
        new_title="X"
    )
    assert res.success is False
    assert "not found" in res.message.lower()

def test_add_duplicate_task(task_service, manager_user, sample_task):
    sample_task.user_id = 3
    task_service.add_task(sample_task, manager_user)
    duplicate = Task(
        title=sample_task.title,
        description="desc",
        status=TaskStatus.TODO,
        priority=TaskPriority.LOW,
        user_id=3
    )
    res = task_service.add_task(duplicate, manager_user)
    assert res.success is False
    assert "already exists for this user" in res.message.lower()

def test_update_task_duplicate_title(task_service, saved_task, manager_user, normal_user):
    task_service.add_task(Task(
        title="Another Task",
        description="desc",
        status=TaskStatus.TODO,
        priority=TaskPriority.MEDIUM,
        user_id=normal_user.id
    ), manager_user)
    res = task_service.update_task(
        task_id=saved_task.id,
        current_user=manager_user,
        new_title="Another Task"
    )
    assert res.success is False
    assert "already exists for this user" in res.message.lower()

def test_get_task_by_id_found(task_service, saved_task):
    res = task_service.get_task_by_task_id(saved_task.id)
    assert res.success is True
    assert res.data.title == saved_task.title

def test_get_task_by_id_not_found(task_service):
    res = task_service.get_task_by_task_id(999)
    assert res.success is False
    assert "not found" in res.message.lower()

def test_get_task_by_user_id_found(task_service, saved_task):
    res = task_service.get_task_by_user_id(saved_task.user_id)
    assert res.success is True
    assert len(res.data) == 1
    assert res.data[0].id == saved_task.id

def test_get_task_by_user_id_not_found(task_service):
    res = task_service.get_task_by_user_id(999)
    assert res.success is False
    assert res.data == []

def test_get_task_by_status_found(task_service, saved_task):
    res = task_service.get_task_by_status(saved_task.status)
    assert res.success is True
    assert len(res.data) >= 1
    assert any(t.id == saved_task.id for t in res.data)

def test_get_task_by_status_not_found(task_service):
    res = task_service.get_task_by_status(TaskStatus.DONE)
    assert res.success in [False, True]
    if not res.success:
        assert res.data == []

def test_get_all_tasks(task_service, saved_task, current_user):
    res = task_service.get_tasks(current_user)
    assert res.success is True
    assert len(res.data) >= 1
    assert any(t.id == saved_task.id for t in res.data)

@pytest.mark.usefixtures("saved_task")
def test_get_tasks_manager(task_service, saved_task):
    manager_user = User(id=999, username="manager", role=UserRole.MANAGER)
    res = task_service.get_tasks(current_user=manager_user)

    assert res.success is True
    assert len(res.data) >= 1
    assert any(task.title == saved_task.title for task in res.data)


@pytest.mark.usefixtures("saved_task")
def test_get_tasks_default_user(task_service, saved_task):
    normal_user = User(id=saved_task.user_id, username="normal_user", role=UserRole.DEFAULT_USER)
    res = task_service.get_tasks(current_user=normal_user)

    assert res.success is True
    assert all(task.user_id == normal_user.id for task in res.data)


def test_get_tasks_default_user_no_tasks(task_service):
    normal_user = User(id=12345, username="no_task_user", role=UserRole.DEFAULT_USER)
    res = task_service.get_tasks(current_user=normal_user)

    assert res.success is True
    assert res.data == []
    assert  "0 task" in res.message.lower()