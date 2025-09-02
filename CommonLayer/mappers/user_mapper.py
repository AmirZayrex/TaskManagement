from DataAccessLayer.models.user import User
from CommonLayer.dto.user_dto import UserDTO
from typing import List
class UserMapper:
    @staticmethod
    def to_dto(user: User) -> UserDTO:
        return UserDTO(
            id=user.id,
            username=user.username,
            full_name=f"{user.first_name} {user.last_name}",
            role=user.role.value
        )

    @staticmethod
    def to_dto_list(users: List[User]) -> list[UserDTO]:
        return [UserMapper.to_dto(u) for u in users]