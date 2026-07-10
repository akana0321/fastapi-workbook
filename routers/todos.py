from fastapi import APIRouter, HTTPException, status

from schemas.todo import Todo, TodoCreate, TodoUpdate
from services import todo_service

router = APIRouter(
  prefix="/todos",
  tags=["todos"],
)


@router.get("/", response_model=list[Todo])
async def get_todos():
  return todo_service.get_todos()


@router.get("/{todo_id}", response_model=Todo)
async def get_todo(todo_id: int):
  todo = todo_service.get_todo(todo_id)

  if todo is None:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Todo not found",
    )

  return todo


@router.post(
  "/",
  response_model=Todo,
  status_code=status.HTTP_201_CREATED,
)
async def create_todo(payload: TodoCreate):
  return todo_service.create_todo(payload)


@router.patch("/{todo_id}", response_model=Todo)
async def update_todo(todo_id: int, payload: TodoUpdate):
  todo = todo_service.update_todo(todo_id, payload)

  if todo is None:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Todo not found",
    )

  return todo

@router.delete(
  "/{todo_id}",
  status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_todo(todo_id: int):
  is_deleted = todo_service.delete_todo(todo_id)

  if not is_deleted:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Todo not found",
    )