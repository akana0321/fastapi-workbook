from schemas.todo import Todo, TodoCreate, TodoUpdate

todos: list[Todo] = []
next_todo_id = 1

def get_todos() -> list[Todo]:
  return todos

def get_todo(todo_id: int) -> Todo | None:
  for todo in todos:
    if todo.id == todo_id:
      return todo
    
  return None

def create_todo(payload: TodoCreate) -> Todo:
  global next_todo_id

  todo = Todo(
    id=next_todo_id,
    **payload.model_dump()
  )

  todos.append(todo)
  next_todo_id += 1

  return todo

def update_todo(todo_id: int, payload: TodoUpdate) -> Todo | None:
  todo = get_todo(todo_id)

  if todo is None:
    return None
  
  update_date = payload.model_dump(exclude_unset=True)

  for field_name, value in update_date.items():
    setattr(todo, field_name, value)
  
  return todo

def delete_todo(todo_id: int) -> bool:
  for index, todo in enumerate(todos):
    if todo.id == todo_id:
      todos.pop(index)
      return True

  return False