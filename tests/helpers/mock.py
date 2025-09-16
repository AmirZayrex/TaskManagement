from typing import List, Optional
from tests.helpers.simple_models import Task

class FakeTaskRepo:
    def __init__(self):
        self._data: List[Task] = []
        self._next_id = 1

    def save(self, task: Task) -> Task:
        if task.id is None:
            task.id = self._next_id
            self._next_id += 1
            self._data.append(task)
            return task
        # Update
        for i, t in enumerate(self._data):
            if t.id == task.id:
                self._data[i] = task
                return task
        raise ValueError("Task not found for update")

    def get_by_id(self, task_id: int) -> Optional[Task]:
        for t in self._data:
            if t.id == task_id:
                return t
        return None

    def list_all(self) -> List[Task]:
        return list(self._data)

    def delete(self, task_id: int) -> bool:
        for i, t in enumerate(self._data):
            if t.id == task_id:
                del self._data[i]
                return True
        return False

    def get_by_user_id(self, user_id: int):
        """برگردوندن همه تسک‌های یک کاربر خاص"""
        return [t for t in self._data if t.owner_id == user_id]

    def add(self, task: Task) -> Task:
        """شبیه‌سازی ذخیره‌سازی تسک در دیتابیس"""
        if task.id is None:
            task.id = self._next_id
            self._next_id += 1
        self._data.append(task)
        return task

    def seed(self, tasks: List[Task]):
        """برای قرار دادن داده اولیه در ریپو در setup تست"""
        for task in tasks:
            if task.id is None:
                task.id = self._next_id
                self._next_id += 1
            self._data.append(task)