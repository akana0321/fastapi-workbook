from typing import Any

from schemas.todo import Todo

todos: list[Todo] = []
next_todo_id = 1

def find_all() -> list[Todo]:
  return todos

def find_by_id(todo_id: int) -> Todo | None:
  for todo in todos:
    if todo.id == todo_id:
      return todo
    
  return None

def insert(*, title: str, description: str | None = None) -> Todo:
  global next_todo_id

  todo = Todo(
    id=next_todo_id,
    title=title,
    description=description,
    completed=False,
  )

  todos.append(todo)
  next_todo_id += 1

  return todo

def update_by_id(
    todo_id: int,
    update_data: dict[str, Any],
) -> Todo | None:
  todo = find_by_id(todo_id)

  if todo is None:
    return None

  for field_name, value in update_data.items():
    setattr(todo, field_name, value)

  return todo

def delete_by_id(todo_id: int) -> bool:
  for index, todo in enumerate(todos):
    if todo.id == todo_id:
      todos.pop(index)
      return True
    
  return False