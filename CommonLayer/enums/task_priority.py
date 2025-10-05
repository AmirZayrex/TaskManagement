# from enum import Enum
#
# class TaskPriority(Enum):
#     # LOW = ("low", 1)
#     # MEDIUM = ("medium", 2)
#     # HIGH = ("high", 3)

#
#     def __init__(self, label, level):
#         self.label = label
#         self.level = level
#
#     @property
#     def is_high_priority(self):
#         return self.level > 2

from enum import Enum

class TaskPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    def __init__(self, label):
        self.label = label