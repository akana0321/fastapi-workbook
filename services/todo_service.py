from sqlalchemy.orm import Session

from models.todo import TodoEntity
from repositories import todo_repository
from schemas.todo import TodoCreate, TodoUpdate

def get_todos(db: Session) -> list[TodoEntity]:
  return todo_repository.find_all(db)

def get_todo(db: Session, todo_id: int) -> TodoEntity | None:
  return todo_repository.find_by_id(db, todo_id)

def create_todo(db: Session, payload: TodoCreate) -> TodoEntity:
  todo = TodoEntity(
    **payload.model_dump(),
  )

  todo_repository.add(db, todo)

  db.commit()
  db.refresh(todo)

  return todo

def update_todo(
    db: Session,
    todo_id: int,
    payload: TodoUpdate,
) -> TodoEntity | None:
  todo = todo_repository.find_by_id(db, todo_id)

  if todo is None: 
    return None
  
  update_data = payload.model_dup(exclude_unset=True)

  for field_name, value in update_data.items():
    setattr(todo, field_name, value)

  db.commit()
  db.refresh(todo)

  return todo

def delete_todo(db: Session, todo_id: int) -> bool:
  todo = todo_repository.find_by_id(db, todo_id)

  if todo is None:
    return False
  
  todo_repository.delete(db, todo)

  db.commit()

  return True