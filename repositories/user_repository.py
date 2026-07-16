from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import UserEntity

class UserRepository:
  def __init__(self, db: Session):
    self.db = db

  def find_by_email(
      self,
      email: str,
  ) -> UserEntity | None:
    statement = select(UserEntity).where(
      UserEntity.email == email
    )

    return self.db.scalar(statement)
  
  def add(self, user: UserEntity) -> None:
    self.db.add(user)