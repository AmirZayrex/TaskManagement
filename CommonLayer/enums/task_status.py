from enum import Enum

class TaskStatus(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    REQUEST_DONE = "request_done"
    DONE = "done"