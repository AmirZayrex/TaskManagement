from dataclasses import dataclass
from CommonLayer.enums.user_role import UserRole
@dataclass
class UserDTO:
    id: int
    username: str
    full_name: str
    role: UserRole
    