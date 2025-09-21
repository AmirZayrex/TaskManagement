from DataAccessLayer.models.user import User
from CommonLayer.dto.user_dto import UserDTO
from typing import List, Union, Optional
from CommonLayer.enums.user_role import UserRole

def to_user_role_enum(value: Union[str, UserRole, None]) -> Optional[UserRole]:
    if value is None:
        return None
    if isinstance(value, UserRole):
        return value
    if isinstance(value, str):
        try:
            return UserRole(value)
        except ValueError:
            try:
                return UserRole[value.replace(" ", "_").upper()]

            except KeyError:
                return None
    return None

class UserMapper:
    @staticmethod
    def to_entity(dto: UserDTO) -> User:
        kwargs = {
            "full_name": dto.full_name,
            "username": dto.username,
            "role": to_user_role_enum(dto.role)
        }
        kwargs = {k: v for k, v in kwargs.items() if v is not None}
        return User(**kwargs)

    @staticmethod
    def to_dto(entity: User) -> UserDTO:
        return UserDTO(
            id= getattr(entity, "id", None),
            full_name= f"{entity.first_name} {entity.last_name}",
            username=entity.username,
            role=to_user_role_enum(entity.role)
        )

    # @staticmethod
    # def to_dto_list(entities: List[User]) -> List[UserDTO]:
    #     return [
    #         UserDTO(
    #             id=getattr(u, "id", None),
    #             full_name=f"{u.first_name} {u.last_name}",
    #             username=u.username,
    #             role=to_user_role_enum(u.role)
    #         )
    #         for u in entities
    #     ]
    @staticmethod
    def to_dto_list(entities: List[User]) -> List[UserDTO]:
        return [
            UserDTO(
                id=getattr(entity, "id", None),
                full_name=f"{entity.first_name} {entity.last_name}",
                username=entity.username,
                role=to_user_role_enum(entity.role)
            )
            for entity in entities
        ]