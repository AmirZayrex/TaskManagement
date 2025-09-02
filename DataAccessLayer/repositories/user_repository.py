from typing import Optional, List

from sqlalchemy.orm import Session
from DataAccessLayer.repositories.base_repository import BaseRepository
from CommonLayer.enums.user_role import UserRole
from DataAccessLayer.models.user import User

class UserRepository(BaseRepository[User]):
    def __init__(self, session: Session):
        self.session = session
        super().__init__(session, User)

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.first_where(User.id == user_id)

    def get_by_username(self, username: str) -> Optional[User]:
        return self.first_by_filter(username=username)

    def get_by_role(self, role: UserRole) -> List[User]:
        return self.list_by_filter(role=role)

    def get_all(self) -> List[User]:
        return self.list_by_filter()