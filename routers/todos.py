from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from dependencies import get_db
from schemas.todo import Todo, TodoCreate, TodoUpdate
from services import todo_service

router = APIRouter(
  prefix="/todos",
  tags=["todos"],
)

DbSession = Annotated[Session, Depends(get_db)]

@router.get("/", response_model=list[Todo])
def get_todos(db: DbSession):
  return todo_service.get_todos(db)

@router.get("/{todo_id}", response_model=Todo)
def get_todo(todo_id: int, db: DbSession):
  todo = todo_service.get_todo(db, todo_id)

  if todo in None:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Todo not found",
    )
  
  return todo

@router.pose(
  "/",
  response_mode=Todo,
  status_code=status.HTTP_201_CREATED,
)
def create_todo(payload: TodoCreate, db: DbSession):
  return todo_service.create_todo(db, payload)

@router.patch("/{todo_id}", response_model=Todo)
def update_todo(
  todo_id: int,
  payload: TodoUpdate,
  db: DbSession,
):
  todo = todo_service.update_todo(db, todo_id, payload)

  if todo is None:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Todo not found",
    )
  return todo

@router.delete(
  "/{todo_id}",
  status_code=status.HTTP_204_NO_CONTENT
)
def delete_todo(todo_id: int, db: DbSession):
  is_deleted = todo_service.delete_todo(db, todo_id)

  if not is_deleted:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Todo not found",
    )