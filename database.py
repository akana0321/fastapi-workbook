from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from core.config import settings


# 애플리케이션 전체에서 하나를 유지
engine = create_engine(
  settings.database_url,
  echo=True,
)

'''
요청마다 별도 Session을 만들어 쓰는 구조
Session은 하나의 트랜잭션을 나타내는 상태 객체라 여러 요청이 공유하면 안 된다
'''
SesstionLocal = sessionmaker(
  bind=engine,
  autoflush=False,
  expire_on_commit=False,
)

class Base(DeclarativeBase):
  pass

def create_tables() -> None:
  from models.todo import TodoEntity

  Base.metadata.create_all(bind=engine)