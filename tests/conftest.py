import os
from collections.abc import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from database import Base
from models.todo import TodoEntity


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

@pytest.fixture(scope="session", autouse=True)
def prepare_test_database() -> Generator[None, None, None]:
  # 테스트 시작 전 스키마 초기화
  Base.metadata.drop_all(bind=test_engine)
  Base.metadata.create_all(bind=test_engine)

  yield

  # 전체 테스트가 끝난 후 테스트 테이블 제거
  Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def db_session() -> Generator[Session, None, None]:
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