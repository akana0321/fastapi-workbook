from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from dependencies import get_todo_service
from schemas.todo import Todo, TodoCreate, TodoUpdate
from services.todo_service import TodoService

router = APIRouter(
  prefix="/todos",
  tags=["todos"],
)

TodoServiceDep = Annotated[TodoService, Depends(get_todo_service)]

@router.get("/", response_model=list[Todo])
def get_todos(todo_service: TodoServiceDep):
  return todo_service.get_todos()

@router.get("/{todo_id}", response_model=Todo)
def get_todo(todo_id: int, todo_service: TodoServiceDep):
  return todo_service.get_todo(todo_id)

@router.post(
  "/",
  response_model=Todo,
  status_code=status.HTTP_201_CREATED,
)
def create_todo(
  payload: TodoCreate,
  todo_service: TodoServiceDep,
):
  return todo_service.create_todo(payload)

@router.patch("/{todo_id}", response_model=Todo)
def update_todo(
  todo_id: int,
  payload: TodoUpdate,
  todo_service: TodoServiceDep,
):
  return todo_service.update_todo(todo_id, payload)

@router.delete(
  "/{todo_id}",
  status_code=status.HTTP_204_NO_CONTENT,
)
def delete_todo(
  todo_id: int,
  todo_service: TodoServiceDep,
):
  return todo_service.delete_todo(todo_id)