import pytest
from sqlalchemy.orm import Session

from models.todo import TodoEntity
from repositories.todo_repository import TodoRepository


pytestmark = pytest.mark.integration

'''
테스트 DB 생성
docker compose exec db psql -U fastapi -d postgres -c "CREATE DATABASE fastapi_workbook_test;
'''

def create_todo_entity(
  *,
  title: str = "Repository 테스트",
  description: str | None = "실제 PostgreSQL 테스트",
  done: bool = False,
  priority: int = 1,
) -> TodoEntity:
  return TodoEntity(
    title=title,
    description=description,
    done=done,
    priority=priority,
  )

def test_add_and_find_by_id(
    db_session: Session,
):
  repository = TodoRepository(db_session)
  todo = create_todo_entity()

  repository.add(todo)
  db_session.flush()

  result = repository.find_by_id(todo.id)

  assert todo.id is not None
  assert result is not None
  assert result.id == todo.id
  assert result.title == "Repository 테스트"
  assert result.priority == 1

def test_find_all_returns_todos_in_id_order(
    db_session: Session
):
  repository = TodoRepository(db_session)

  first = create_todo_entity(
    title="첫 번째 Todo",
    priority=1,
  )
  second = create_todo_entity(
    title="두 번째 Todo",
    priority=2,
  )

  repository.add(first)
  repository.add(second)
  db_session.flush()

  result = repository.find_all()

  assert len(result) == 2
  assert [todo.title for todo in result] == [
    "첫 번째 Todo",
    "두 번째 Todo",
  ]
  assert result[0].id < result[1].id

def test_find_by_id_returns_none_when_missing(
    db_session: Session,
):
  repository = TodoRepository(db_session)

  result = repository.find_by_id(999999)

  assert result is None

def test_delete_removes_todo(
    db_session: Session,
):
  repository = TodoRepository(db_session)
  todo = create_todo_entity(title="삭제 대상")

  repository.add(todo)
  db_session.flush()

  todo_id = todo.id

  repository.delete(todo)
  db_session.flush()

  result = repository.find_by_id(todo_id)

  assert result is None