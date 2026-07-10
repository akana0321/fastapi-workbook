from repositories import todo_repository
from schemas.todo import Todo, TodoCreate, TodoUpdate

todos: list[Todo] = []
next_todo_id = 1

def get_todos() -> list[Todo]:
  return todo_repository.find_all()

def get_todo(todo_id: int) -> Todo | None:
  return todo_repository.find_by_id(todo_id)

def create_todo(payload: TodoCreate) -> Todo:
  return todo_repository.insert(
    title=payload.title,
    description=payload.description,
  )

def update_todo(todo_id: int, payload: TodoUpdate) -> Todo | None:
  update_data = payload.model_dump(exclude_unset=True)

  return todo_repository.update_by_id(
    todo_id=todo_id,
    update_data=update_data,
  )

def delete_todo(todo_id: int) -> bool:
  return todo_repository.delete_by_id(todo_id)