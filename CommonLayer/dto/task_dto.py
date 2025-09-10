from dataclasses import dataclass
from typing import Optional

@dataclass
class TaskDTO:
    id: Optional[int] = None
    title: str = ""
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    user_id: Optional[int] = None
    user_username: Optional[str] = None