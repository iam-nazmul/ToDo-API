from app.models.todo import Todo
from app.repositories.todo_repository import TodoRepository
from app.schemas.todo import TodoCreate, TodoUpdate


class TodoService:
    """Business logic — talks to the repository, never to the DB session directly."""

    def __init__(self, repository: TodoRepository) -> None:
        self._repository = repository

    async def create_todo(self, data: TodoCreate) -> Todo:
        todo = Todo(
            title=data.title,
            description=data.description,
            completed=data.completed,
        )
        return await self._repository.create(todo)

    async def get_todo(self, todo_id: int) -> Todo | None:
        return await self._repository.get(todo_id)

    async def list_todos(
        self,
        *,
        completed: bool | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Todo]:
        return await self._repository.list(completed=completed, skip=skip, limit=limit)

    async def replace_todo(self, todo_id: int, data: TodoUpdate) -> Todo | None:
        """Full replace (PUT): apply every field from the payload.

        ``title`` is required on the model, so if it's omitted from a "full
        replace" body we keep the existing title rather than violating the
        not-null constraint.
        """
        todo = await self._repository.get(todo_id)
        if todo is None:
            return None
        update_data = data.model_dump()
        if update_data["title"] is None:
            update_data["title"] = todo.title
        return await self._repository.update(todo, update_data)

    async def update_todo(self, todo_id: int, data: TodoUpdate) -> Todo | None:
        """Partial update (PATCH): only apply fields explicitly set by the caller."""
        todo = await self._repository.get(todo_id)
        if todo is None:
            return None
        update_data = data.model_dump(exclude_unset=True)
        if update_data.get("title") is None:
            update_data.pop("title", None)
        return await self._repository.update(todo, update_data)

    async def delete_todo(self, todo_id: int) -> bool:
        todo = await self._repository.get(todo_id)
        if todo is None:
            return False
        await self._repository.delete(todo)
        return True
