from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.todo import Todo


class TodoRepository:
    """DB queries only — no business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, todo: Todo) -> Todo:
        self._db.add(todo)
        await self._db.commit()
        await self._db.refresh(todo)
        return todo

    async def get(self, todo_id: int) -> Todo | None:
        return await self._db.get(Todo, todo_id)

    async def list(
        self,
        *,
        completed: bool | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Todo]:
        stmt = select(Todo).order_by(Todo.id)
        if completed is not None:
            stmt = stmt.where(Todo.completed == completed)
        stmt = stmt.offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def update(self, todo: Todo, data: dict[str, Any]) -> Todo:
        for field, value in data.items():
            setattr(todo, field, value)
        await self._db.commit()
        await self._db.refresh(todo)
        return todo

    async def delete(self, todo: Todo) -> None:
        await self._db.delete(todo)
        await self._db.commit()
