from tests.helpers.simple_models import Task

class FakeTaskRepo:
    def __init__(self):
        self.tasks = []

    def add(self, task: Task) -> Task:
        task.id = len(self.tasks) + 1
        self.tasks.append(task)
        return task

    def get_by_user_id(self, user_id):
        return [t for t in self.tasks if t.user_id == user_id]

    def get_by_id(self, task_id):
        for t in self.tasks:
            if t.id == task_id:
                return t
        return None

    def update_task_information(self, task_id, new_title=None,
                                new_description=None, new_status=None,
                                new_priority=None, new_user_id=None) -> bool:
        task = self.get_by_id(task_id)
        if not task:
            return False
        if new_title: task.title = new_title
        if new_description: task.description = new_description
        if new_status: task.status = new_status
        if new_priority: task.priority = new_priority
        if new_user_id: task.user_id = new_user_id
        return True

    def delete(self, task):
        if task in self.tasks:
            self.tasks.remove(task)
            return True
        return False