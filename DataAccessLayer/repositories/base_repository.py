# DataAccessLayer/repositories/base_repository.py
from typing import TypeVar, Generic, Type, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.sql.elements import ColumnElement

T = TypeVar("T")  # نماینده‌ی نوع مدل (مثل User یا Task)

class BaseRepository(Generic[T]):
    def __init__(self, session: Session, model: Type[T]) -> None:
        self.session = session
        self.model = model

    def list_by_filter(self, **filters) -> List[T]:
        stmt = select(self.model).filter_by(**filters)
        return list(self.session.scalars(stmt).all())

    def list_where(self, *conditions: ColumnElement) -> List[T]:
        stmt = select(self.model).where(*conditions)
        return list(self.session.scalars(stmt).all())

    def first_by_filter(self, **filters) -> Optional[T]:
        stmt = select(self.model).filter_by(**filters)
        return self.session.scalars(stmt).first()

    def first_where(self, *conditions: ColumnElement) -> Optional[T]:
        stmt = select(self.model).where(*conditions)
        return self.session.scalars(stmt).first()

    def add(self, obj: T) -> T:
        self.session.add(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj

    def update(self, obj: T) -> T:
        obj = self.session.merge(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj

    def delete(self, obj: T) -> None:
        self.session.delete(obj)
        self.session.commit()