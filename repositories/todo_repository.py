from sqlalchemy import select
from sqlalchemy.orm import Session

from models.todo import TodoEntity

class TodoRepository:
  def __init__(self, db: Session):
    self.db = db

  def find_all(self) -> list[TodoEntity]:
    statement = select(TodoEntity).order_by(TodoEntity.id)
    return list(self.db.scalars(statement))
  
  def find_by_id(self, todo_id: int) -> TodoEntity | None:
    return self.db.get(TodoEntity, todo_id)
  
  def add(self, todo: TodoEntity) -> None:
    self.db.add(todo)

  def delete(self, todo: TodoEntity) -> None:
    self.db.delete(todo)