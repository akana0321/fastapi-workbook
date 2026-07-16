from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from services.todo_service import TodoService
from services.user_service import UserService

def get_db() -> Generator[Session, None, None]:
  db = SessionLocal()

  try:
    yield db
  finally:
    db.close()

def get_todo_service(
    db: Annotated[Session, Depends(get_db)],
) -> TodoService:
  return TodoService(db)

def get_user_service(
    db: Annotated[Session, Depends(get_db)],
) -> UserService:
  return UserService(db)