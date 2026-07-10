from fastapi import APIRouter, HTTPException, status

from schemas.todo import Todo, TodoCreate, TodoUpdate

router = APIRouter(
  prefix="/todos",
  tags=["todos"],
)

todos: list[Todo] = []
next_todo_id = 1

@router.get("/", response_model=list[Todo])
async def get_todos():
  return todos

@router.get("/{todo_id}", response_model=Todo)
async def get_todo(todo_id: int):
  for todo in todos:
    if todo.id == todo_id:
      return todo

  raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Todo not found"
  )

@router.post(
  "/",
  response_model=Todo,
  status_code=status.HTTP_201_CREATED
)
async def create_todo(payload: TodoCreate):
  global next_todo_id

  todo = Todo(
    id=next_todo_id,
    **payload.model_dump()
  )

  todos.append(todo)
  next_todo_id += 1

  return todo

@router.patch("/{todo_id}", response_model=Todo)
async def update_todo(todo_id: int, payload: TodoUpdate):
  for todo in todos:
    if todo.id == todo_id:
      update_data = payload.model_dump(exclude_unset=True)

      for field_name, value in update_data.items():
        setattr(todo, field_name, value)

      return todo
  
  raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Todo not found"
  )

@router.delete(
  "/{todo_id}",
  status_code=status.HTTP_204_NO_CONTENT
)
async def delete_todo(todo_id: int):
  for index, todo in enumerate(todos):
    if todo.id == todo_id:
      todos.pop(index)
      return

  raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Todo not found"
  )