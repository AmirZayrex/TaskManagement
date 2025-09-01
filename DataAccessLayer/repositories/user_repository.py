from typing import Optional, List, cast
from sqlalchemy import select
from sqlalchemy.orm import Session
from DataAccessLayer.models.user import User
class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_user(self, user: User) -> Optional[User]:
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def get_user_by_id(self, user_id:int) -> Optional[User]:
        return self.session.get(User, user_id)

    def get_user_by_username(self, username: str) -> Optional[User]:
        return self.session.query(User).filter_by(username=username).first()

    def get_all_users(self) -> List[User]:
        stmt = select(User)
        users = cast(List[User], self.session.scalars(stmt).all())
        return users

    def get_user_by_role(self):
        ...

# TODO Add Change role (fqt baraye admin show beshe) (Ba estafade az method set_current_user az home_Frame)
# TODO Add Change status