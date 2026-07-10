from sqlalchemy import select
from sqlalchemy.orm import Session

from models.todo import TodoEntity

def find_all(db: Session) -> list[TodoEntity]:
  statement = select(TodoEntity).order_by(TodoEntity.id)

  return list(db.scalars(statement))

def find_by_id(db: Session, todo_id: int) -> TodoEntity | None:
  return db.get(TodoEntity, todo_id)

def add(db: Session, todo: TodoEntity) -> None:
  db.add(todo)

def delete(db: Session, todo: TodoEntity) -> None:
  db.delete(todo)