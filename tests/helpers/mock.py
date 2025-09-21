from typing import List, Optional, Any
from DataAccessLayer.models.user import User
from CommonLayer.enums.user_role import UserRole

class FakeTaskRepo:
    def __init__(self):
        self._data: List[Any] = []
        self._next_id = 1

    # ---------- helpers for different model shapes ----------
    def _get_id(self, task: Any) -> Optional[int]:
        return getattr(task, "id", None)

    def _get_owner_id(self, task: Any) -> Optional[int]:
        # support owner_id (simple models) and user_id (db model)
        return getattr(task, "owner_id", getattr(task, "user_id", None))

    def _set_owner_id(self, task: Any, value: int) -> None:
        if hasattr(task, "owner_id"):
            setattr(task, "owner_id", value)
        elif hasattr(task, "user_id"):
            setattr(task, "user_id", value)
        else:
            setattr(task, "owner_id", value)  # fallback

    def _get_description(self, task: Any) -> Optional[str]:
        return getattr(task, "description", getattr(task, "desc", None))

    def _set_description(self, task: Any, value: str) -> None:
        if hasattr(task, "description"):
            setattr(task, "description", value)
        elif hasattr(task, "desc"):
            setattr(task, "desc", value)
        else:
            setattr(task, "description", value)

    # ---------- CRUD-like ops ----------
    def add(self, task: Any) -> Any:
        """simulate insert (assign id if missing) and return entity."""
        if self._get_id(task) is None:
            # try to set id on task object
            if hasattr(task, "id"):
                setattr(task, "id", self._next_id)
            else:
                # dynamic attribute if model allows
                setattr(task, "id", self._next_id)
            self._next_id += 1
        self._data.append(task)
        return task

    def save(self, task: Any) -> Any:
        """alias for add/save semantics"""
        return self.add(task)

    def get_by_id(self, task_id: int) -> Optional[Any]:
        for t in self._data:
            if self._get_id(t) == task_id:
                return t
        return None

    def list_all(self) -> List[Any]:
        return list(self._data)

    def delete(self, task_or_id: Any) -> bool:
        # accept task object or id
        if isinstance(task_or_id, int):
            tid = task_or_id
        else:
            tid = self._get_id(task_or_id)
        for i, t in enumerate(self._data):
            if self._get_id(t) == tid:
                del self._data[i]
                return True
        return False

    def get_by_user_id(self, user_id: int) -> List[Any]:
        """Return tasks for a user (works with owner_id or user_id)."""
        return [t for t in self._data if self._get_owner_id(t) == user_id]

    def update_task_information(
            self,
            task_id: int,
            new_title: Optional[str] = None,
            new_description: Optional[str] = None,
            new_status: Optional[Any] = None,
            new_priority: Optional[Any] = None,
            new_user_id: Optional[int] = None
    ) -> bool:
        task = self.get_by_id(task_id)
        if not task:
            return False

        if new_title is not None:
            setattr(task, "title", new_title)

        if new_description is not None:
            self._set_description(task, new_description)

        if new_status is not None:
            setattr(task, "status", new_status)

        if new_priority is not None:
            setattr(task, "priority", new_priority)

        if new_user_id is not None:
            self._set_owner_id(task, new_user_id)

        return True

    def get_by_status(self, status):
        return [t for t in self._data if t.status == status]

    def get_all(self):
        return self._data.copy()


    def seed(self, tasks: List[Any]):
        """برای populate داده اولیه در setup تست"""
        for task in tasks:
            if self._get_id(task) is None:
                if hasattr(task, "id"):
                    setattr(task, "id", self._next_id)
                else:
                    setattr(task, "id", self._next_id)
                self._next_id += 1
            self._data.append(task)


class FakeUserRepo:
    def __init__(self):
        self._data: List[User] = []
        self._counter = 1

    def get_by_id(self, user_id: int) -> Optional[User]:
        return next((u for u in self._data if u.id == user_id), None)

    def get_by_username(self, username: str) -> Optional[User]:
        return next((u for u in self._data if u.username == username), None)

    def list_all_users(self) -> List[User]:
        return list(self._data)

    def get_all_default_users(self) -> List[User]:
        return [u for u in self._data if u.role == UserRole.DEFAULT_USER]

    def seed(self, users: List[User]):
        for u in users:
            if not u.id:
                u.id = self._counter
                self._counter += 1
            self._data.append(u)