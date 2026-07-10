from sqlalchemy.orm import Session

from models.todo import TodoEntity
from repositories.todo_repository import TodoRepository
from schemas.todo import TodoCreate, TodoUpdate

class TodoService:
  def __init__(self, db: Session):
    self.db = db
    self.todo_repository = TodoRepository(db)

  def get_todos(self) -> list[TodoEntity]:
    return self.todo_repository.find_all()
  
  def get_todo(self, todo_id: int) -> TodoEntity | None:
    return self.todo_repository.find_by_id(todo_id)
  
  def create_todo(self, payload: TodoCreate) -> TodoEntity:
    todo = TodoEntity(**payload.model_dump())

    self.todo_repository.add(todo)

    self.db.commit()
    self.db.refresh(todo)

    return todo
  
  def update_todo(
      self,
      todo_id: int,
      payload: TodoUpdate
  ) -> TodoEntity | None:
    todo = self.todo_repository.find_by_id(todo_id)

    if todo is None:
      return None
    
    update_data = payload.model_dump(exclude_unset=True)

    for field_name, value in update_data.items():
      setattr(todo, field_name, value)

    self.db.commit()
    self.db.refresh(todo)

    return todo
  
  def delete_todo(self, todo_id: int) -> bool:
    todo = self.todo_repository.find_by_id(todo_id)

    if todo is None:
      return False
    
    self.todo_repository.delete(todo)

    self.db.commit()
    
    return True