import pytest


def test_get_by_id_found(saved_user, user_service):
    res = user_service.get_user_by_id(saved_user.id)
    assert res.success is True
    assert "successfully" in res.message.lower()
    assert res.data.username == saved_user.username


def test_get_by_id_not_found(user_service):
    res = user_service.get_user_by_id(999)
    assert res.success is False
    assert "not found" in res.message.lower()


# ---------- get_user_by_username ----------
def test_get_user_by_username_found(saved_user, user_service):
    res = user_service.get_user_by_username(saved_user.username)
    assert res.success is True
    assert "successfully" in res.message.lower()
    assert res.data.role == saved_user.role


def test_get_user_by_username_not_found(user_service):
    res = user_service.get_user_by_username("nonexistent")
    assert res.success is False
    assert "not found" in res.message.lower()


# ---------- get_all_default_users ----------
def test_get_all_users(user_service, saved_user):
    res = user_service.get_all_default_users()
    assert res.success is True
    assert isinstance(res.data, list)
    assert any(u.id == saved_user.id for u in res.data)


def test_get_all_users_empty():
    from tests.helpers.mock import FakeUserRepo
    from BusinessLogicLayer.services.user_service import UserService

    empty_repo = FakeUserRepo()
    empty_repo._data.clear()
    service = UserService(empty_repo)

    res = service.get_all_default_users()

    assert res.success is True
    assert res.data == []

# ---------- login ----------
def test_login_success(user_service, user_with_password):
    res = user_service.login(user_with_password.username, user_with_password.password)
    assert res.success is True
    assert "successful" in res.message.lower()
    assert res.data.username == user_with_password.username

@pytest.mark.parametrize(
    "user_id, expected_success, expected_msg_contains",
    [
        (-1, False, "not found"),
        (0, False, "not found"),
        (1234, False, "not found"),
        (None, False, "not found")
    ]
)
def test_get_by_id_edge_cases(user_service, user_id, expected_success, expected_msg_contains):
    res = user_service.get_user_by_id(user_id)

    assert res.success is expected_success
    assert expected_msg_contains.lower() in res.message.lower()


@pytest.mark.parametrize(
    "user_id",
    [
        "abc",
        3.14,
        [],
        {},
    ]
)
def test_get_by_id_invalid_types(user_service, user_id):
    with pytest.raises(TypeError):
        user_service.get_user_by_id(user_id)


@pytest.mark.parametrize(
    "username, expected_success, expected_msg_contains",
    [
        ("nonexistent", False, "not found"),
        (None, False, "not found"),
        ("", False, "not found")
    ]
)
def test_get_by_username_edge_cases(user_service, username, expected_success, expected_msg_contains):
    res = user_service.get_user_by_username(username)

    assert res.success is expected_success
    assert expected_msg_contains.lower() in res.message.lower()


@pytest.mark.parametrize(
    "username",
    [
        1,
        1.5,
        [],
        {}
    ]
)
def test_get_by_username_invalid_types(user_service, username):
    with pytest.raises(TypeError):
        user_service.get_user_by_username(username)

@pytest.mark.parametrize(

    "username, password, expected_success, expected_msg_contains",
    [
    ("", "", False, "required"),
    ("", "123", False, "required"),
    ("amir1", "", False, "required"),
    (None, "123", False, "required"),
    ("guest_user", "12345", False, "invalid"),
    ("zayrex1", "wrong_password", False, "invalid")
    ]
)
def test_login_edge_cases(user_service, username, password, expected_success, expected_msg_contains):
    res = user_service.login(username, password)

    assert res.success is expected_success
    assert expected_msg_contains.lower() in res.message.lower()


@pytest.mark.parametrize(
    "username, password",
    [
        (123, "pass123"),
        (3.14, "pass123"),
        ([], "pass123"),
        ({}, "pass123"),
        ("validuser", 123),
        ("validuser", 3.14),
        ("validuser", []),
        ("validuser", {}),
    ]
)
def test_login_invalid_types(user_service, username, password):
    with pytest.raises(TypeError):
        user_service.login(username, password)


def test_get_user_by_id_repo_exception(user_service, user_repo):
    def broken_get_by_id(_):
        raise Exception("DB connection lost")
    user_repo.get_by_id = broken_get_by_id

    res = user_service.get_user_by_id(1)

    assert res.success is False
    assert "error" in res.message.lower()

def test_login_repo_exception(user_service, user_repo):
    def broken_get_by_username(_):
        raise Exception("Something went wrong")
    user_repo.get_by_username = broken_get_by_username

    res = user_service.login("user", "pass")

    assert res.success is False
    assert "error" in res.message.lower()