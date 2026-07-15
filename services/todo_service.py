from sqlalchemy.orm import Session

from core.exceptions import TodoNotFoundError
from models.todo import TodoEntity
from repositories.todo_repository import TodoRepository
from schemas.todo import TodoCreate, TodoUpdate

class TodoService:
  def __init__(self, db: Session):
    self.db = db
    self.todo_repository = TodoRepository(db)

  def get_todos(self) -> list[TodoEntity]:
    return self.todo_repository.find_all()
  
  def get_todo(self, todo_id: int) -> TodoEntity:
    todo = self.todo_repository.find_by_id(todo_id)

    if todo is None:
      raise TodoNotFoundError(todo_id)
    
    return todo
  
  def create_todo(self, payload: TodoCreate) -> TodoEntity:
    todo = TodoEntity(**payload.model_dump())

    with self.db.begin():
      self.todo_repository.add(todo)

      # INSERT SQL을 DB에 전송하되 아직 commit하지 않는다.
      self.db.flush()

      # DB에서 생성된 id, default 값 등을 다시 조회한다.
      self.db.refresh(todo)

    return todo
  
  def update_todo(
      self,
      todo_id: int,
      payload: TodoUpdate,
  ) -> TodoEntity:
    with self.db.begin():
      todo = self.todo_repository.find_by_id(todo_id)

      if todo is None:
        raise TodoNotFoundError(todo_id)
      
      update_data = payload.model_dump(exclude_unset=True)

      for field_name, value in update_data.items():
        setattr(todo, field_name, value)

      self.db.flush()
      self.db.refresh(todo)

    return todo
  
  def delete_todo(self, todo_id: int) -> bool:
    with self.db.begin():
      todo = self.todo_repository.find_by_id(todo_id)

      if todo is None:
        raise TodoNotFoundError(todo_id)
      
      self.todo_repository.delete(todo)

    return True