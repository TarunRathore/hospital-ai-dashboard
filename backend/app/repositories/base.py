from typing import Generic, TypeVar

from sqlmodel import Session, SQLModel, select

ModelType = TypeVar("ModelType", bound=SQLModel)


class BaseRepository(Generic[ModelType]):
    def __init__(self, session: Session, model: type[ModelType]) -> None:
        self.session = session
        self.model = model

    def get_by_id(self, entity_id) -> ModelType | None:
        return self.session.get(self.model, entity_id)

    def list_all(self, *, limit: int = 100, offset: int = 0) -> list[ModelType]:
        statement = select(self.model).offset(offset).limit(limit)
        return list(self.session.exec(statement).all())
