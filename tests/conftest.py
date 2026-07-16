import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from database import Base
from dependencies import get_db
from main import app

from models.todo import TodoEntity #naqa: F401
from models.user import UserEntity #naqa: F401


TEST_DATABASE_URL = os.getenv(
  "TEST_DATABASE_URL",
  (
    "postgresql+psycopg://fastapi:fastapi"
    "@localhost:5433/fastapi_workbook_test"
  ),
)

test_database_name = make_url(TEST_DATABASE_URL).database

# 실수로 개발/운영 DB를 초기화하는 것 방지
if not test_database_name or not test_database_name.endswith("_test"):
  raise RuntimeError(
    "Integration tests must use a database ending with '_test'."
  )

test_engine = create_engine(
  TEST_DATABASE_URL,
  echo=False,
)

TestSessionLocal = sessionmaker(
  bind=test_engine,
  autoflush=False,
  expire_on_commit=False,
)


# autouse=True로 두면 DB가 필요 없는 단위 테스트를 실행할 때도 테스트 DB에 연결함
@pytest.fixture(scope="session", autouse=False)
def prepare_test_database() -> Generator[None, None, None]:
  # 테스트 시작 전 스키마 초기화
  Base.metadata.drop_all(bind=test_engine)
  Base.metadata.create_all(bind=test_engine)

  yield

  # 전체 테스트가 끝난 후 테스트 테이블 제거
  Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def db_session(
  prepare_test_database: None
) -> Generator[Session, None, None]:
  connection = test_engine.connect()
  transaction = connection.begin()

  session = Session(
    bind=connection,
    expire_on_commit=False,
    join_transaction_mode="create_savepoint",
  )

  try:
    yield session
  finally:
    session.close()

    # 테스트 중 commit()을 호출했더라도 전체 변경을 취소
    transaction.rollback()
    connection.close()

@pytest.fixture
def clean_test_database(
    prepare_test_database: None,
) -> Generator[None, None, None]:
  def truncate_tables() -> None:
    with test_engine.begin() as connection:
      connection.execute(
        text(
            "TRUNCATE TABLE todos "
            "RESTART IDENTITY CASCADE"
        )
      )

  truncate_tables()

  yield

  truncate_tables()

@pytest.fixture
def api_client(
  clean_test_database: None,
) -> Generator[TestClient, None, None]:
  def override_get_db() -> Generator[Session, None, None]:
    db = TestSessionLocal()

    try:
      yield db
    finally:
      db.close()

  app.dependency_overrides[get_db] = override_get_db

  with TestClient(app) as client:
    yield client

  app.dependency_overrides.pop(get_db, None)