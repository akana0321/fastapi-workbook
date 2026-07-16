from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

class UserEntity(Base):
  __tablename__="users"

  id: Mapped[int] = mapped_column(
    primary_key=True,
  )
  email: Mapped[str] = mapped_column(
    String(255),
    nullable=False,
    unique=True,
    index=True,
  )
  hashed_password: Mapped[str] = mapped_column(
    String(255),
    nullable=False,
  )