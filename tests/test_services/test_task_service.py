def test_add_task_not_manager(task_service, normal_user, sample_task, task_repo):
    res = task_service.add_task(sample_task, normal_user)
    assert res.success is False
    assert "manager" in res.message.lower()
    assert task_repo.list_all() == []


def test_add_task_manager(task_service, manager_user, sample_task, task_repo):
    res = task_service.add_task(sample_task, manager_user)
    assert res.success is True
    assert "task added" in res.message.lower()
    assert task_repo.list_all()[0].title == "Test Task"