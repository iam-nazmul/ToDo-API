from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.todo_repository import TodoRepository
from app.schemas.todo import TodoCreate, TodoRead, TodoUpdate
from app.services.todo_service import TodoService

router = APIRouter(prefix="/todos", tags=["todos"])


def get_todo_service(db: Annotated[AsyncSession, Depends(get_db)]) -> TodoService:
    return TodoService(TodoRepository(db))


ServiceDep = Annotated[TodoService, Depends(get_todo_service)]


@router.post("", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
async def create_todo(payload: TodoCreate, service: ServiceDep) -> TodoRead:
    todo = await service.create_todo(payload)
    return TodoRead.model_validate(todo)


@router.get("", response_model=list[TodoRead])
async def list_todos(
    service: ServiceDep,
    completed: bool | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
) -> list[TodoRead]:
    todos = await service.list_todos(completed=completed, skip=skip, limit=limit)
    return [TodoRead.model_validate(todo) for todo in todos]


@router.get("/{todo_id}", response_model=TodoRead)
async def get_todo(todo_id: int, service: ServiceDep) -> TodoRead:
    todo = await service.get_todo(todo_id)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return TodoRead.model_validate(todo)


@router.put("/{todo_id}", response_model=TodoRead)
async def replace_todo(todo_id: int, payload: TodoUpdate, service: ServiceDep) -> TodoRead:
    todo = await service.replace_todo(todo_id, payload)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return TodoRead.model_validate(todo)


@router.patch("/{todo_id}", response_model=TodoRead)
async def update_todo(todo_id: int, payload: TodoUpdate, service: ServiceDep) -> TodoRead:
    todo = await service.update_todo(todo_id, payload)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return TodoRead.model_validate(todo)


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(todo_id: int, service: ServiceDep) -> None:
    deleted = await service.delete_todo(todo_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
