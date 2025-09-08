from typing import List
import logging

from CommonLayer.models.response import Response
from CommonLayer.decorators.performance_logger import performance_logger
from CommonLayer.decorators.enforce_types import enforce_types
from CommonLayer.mappers.user_mapper import UserMapper
from DataAccessLayer.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    @performance_logger
    @enforce_types
    def login(self, username: str, password: str) -> Response:
        """
        Validate username and password, return UserDTO if successful.
        """
        try:
            if not username or not password:
                logger.warning("[UserService] Username or password not provided.")
                return Response(success=False, message="Username and password are required.")

            user = self.repo.get_by_username(username)
            if not user:
                logger.warning(f"[UserService] User not found, username={username}")
                return Response(success=False, message="User not found.")

            if user.password != password:
                logger.warning(f"[UserService] Invalid password, username={username}")
                return Response(success=False, message="Invalid password.")

            user_dto = UserMapper.to_dto(user)
            logger.info(f"[UserService] Login successful, username={username}")
            return Response(success=True, message="Login successful.", data=user_dto)

        except Exception as e:
            logger.error(f"[UserService] Login error: {e}")
            return Response(success=False, message="An error occurred during login.")

    @performance_logger
    @enforce_types
    def get_user_by_username(self, username: str) -> Response:
        """
        Retrieve a user by username and return as UserDTO.
        """
        try:
            user = self.repo.get_by_username(username)
            if not user:
                logger.warning(f"[UserService] User not found, username={username}")
                return Response(success=False, message="User not found.")

            user_dto = UserMapper.to_dto(user)
            logger.info(f"[UserService] User retrieved successfully, username={username}")
            return Response(success=True, message="User retrieved successfully.", data=user_dto)

        except Exception as e:
            logger.error(f"[UserService] get_user_by_username error: {e}")
            return Response(success=False, message="An error occurred while retrieving user by username.")

    @performance_logger
    @enforce_types
    def get_user_by_id(self, user_id: int) -> Response:
        """
        Retrieve a user by ID and return as UserDTO.
        """
        try:
            user = self.repo.get_by_id(user_id)
            if not user:
                logger.warning(f"[UserService] User not found, user_id={user_id}")
                return Response(success=False, message="User not found.")

            user_dto = UserMapper.to_dto(user)
            logger.info(f"[UserService] User retrieved successfully, user_id={user_id}")
            return Response(success=True, message="User retrieved successfully.", data=user_dto)

        except Exception as e:
            logger.error(f"[UserService] get_user_by_id error: {e}")
            return Response(success=False, message="An error occurred while retrieving user by id.")

    @performance_logger
    @enforce_types
    def get_all_default_users(self) -> Response:
        """
        Retrieve all default users and return a list of UserDTOs.
        """
        try:
            users = self.repo.get_all_default_users()
            if users:
                user_dtos: List = UserMapper.to_dto_list(users)
                logger.info(f"[UserService] Retrieved {len(user_dtos)} default users.")
                return Response(success=True, message="Default users retrieved successfully.", data=user_dtos)

            logger.warning("[UserService] No default users found.")
            return Response(success=False, message="No default users found.", data=[])

        except Exception as e:
            logger.error(f"[UserService] get_all_default_users error: {e}")
            return Response(success=False, message="An error occurred while retrieving default users.", data=[])