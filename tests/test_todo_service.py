from unittest.mock import MagicMock, create_autospec

import pytest
from sqlalchemy.orm import Session

from core.exceptions import TodoNotFoundError
from models.todo import TodoEntity
from repositories.todo_repository import TodoRepository
from schemas.todo import TodoCreate, TodoUpdate
from services.todo_service import TodoService

@pytest.fixture
def db() -> MagicMock:
  return MagicMock(spec=Session)

@pytest.fixture
def repository() -> MagicMock:
  return create_autospec(
    TodoRepository,
    instance=True,
    spec_set=True,
  )

@pytest.fixture
def service(
  db: MagicMock,
  repository: MagicMock,
) -> TodoService:
  service = TodoService(db)

  # TodoService가 생성자 내부에서 만든 실제 Repository
  # 테스트용 Mock Repository로 교체한다.
  service.todo_repository = repository

  return service

def create_todo_entity(
  *,
  todo_id: int = 1,
  title: str = "테스트 Todo",
  description: str | None = "테스트 설명",
  done: bool = False,
  priority: int = 1,
) -> TodoEntity:
  return TodoEntity(
    id=todo_id,
    title=title,
    description=description,
    done=done,
    priority=priority,
  )

def test_get_todos(
    service: TodoService,
    repository: MagicMock,
):
  expected = [
    create_todo_entity(todo_id=1),
    create_todo_entity(todo_id=2, title="두 번째 Todo")
  ]
  repository.find_all.return_value = expected

  result = service.get_todos()

  assert result == expected
  repository.find_all.assert_called_once_with()

def test_get_todo(
    service: TodoService,
    repository: MagicMock,
):
  expected = create_todo_entity(todo_id=1)
  repository.find_by_id.return_value = expected

  result = service.get_todo(1)

  assert result is expected
  repository.find_by_id.assert_called_once_with(1)

def test_get_todo_raises_error_when_missing(
    service: TodoService,
    repository: MagicMock,
):
  repository.find_by_id.return_value = None

  with pytest.raises(TodoNotFoundError) as exc_info:
    service.get_todo(999)

  assert exc_info.value.todo_id == 999
  repository.find_by_id.assert_called_once_with(999)

def test_create_todo(
    service: TodoService,
    db: MagicMock,
    repository: MagicMock,
):
  payload = TodoCreate(
    title="Service 테스트",
    description="생성 로직 테스트",
    priority=3,
  )

  result = service.create_todo(payload)

  repository.add.assert_called_once()

  added_todo = repository.add.call_args.args[0]

  assert isinstance(added_todo, TodoEntity)
  assert added_todo.title == "Service 테스트"
  assert added_todo.description == "생성 로직 테스트"
  assert added_todo.priority == 3
  assert result is added_todo
  
  db.begin.assert_called_once_with()
  db.flush.assert_called_once_with()
  db.refresh.assert_called_once_with(added_todo)

def test_update_todo_updates_only_provided_fields(
  service: TodoService,
  db: MagicMock,
  repository: MagicMock,
):
  todo = create_todo_entity(
    todo_id=1,
    title="기존 제목",
    description="기존 설명",
    done=False,
    priority=1,
  )
  repository.find_by_id.return_value = todo

  payload = TodoUpdate(
    done=True,
    priority=5,
  )

  result = service.update_todo(
    todo_id=1,
    payload=payload,
  )

  assert result is todo

  # 요청에 포함된 필드
  assert todo.done is True
  assert todo.priority == 5

  # 요청에서 생략한 필드
  assert todo.title == "기존 제목"
  assert todo.description == "기존 설명"

  repository.find_by_id.assert_called_once_with(1)
  db.begin.assert_called_once_with()
  db.flush.assert_called_once_with()
  db.refresh.assert_called_once_with(todo)

def test_update_todo_raises_error_when_missing(
    service: TodoService,
    db: MagicMock,
    repository: MagicMock,
):
  repository.find_by_id.return_value = None

  payload = TodoUpdate(done=True)

  with pytest.raises(TodoNotFoundError) as exc_info:
    service.update_todo(
      todo_id=999,
      payload=payload,
    )

  assert exc_info.value.todo_id == 999
  repository.find_by_id.assert_called_once_with(999)
  db.flush.assert_not_called()
  db.refresh.assert_not_called()

def test_delete_todo(
    service: TodoService,
    db: MagicMock,
    repository: MagicMock,
):
  todo = create_todo_entity(todo_id=1)
  repository.find_by_id.return_value = todo

  service.delete_todo(1)

  repository.find_by_id.assert_called_once_with(1)
  repository.delete.assert_called_once_with(todo)
  db.begin.assert_called_once_with()

def test_delete_todo_raises_error_when_missing(
    service: TodoService,
    repository: MagicMock,
):
  repository.find_by_id.return_value = None

  with pytest.raises(TodoNotFoundError) as exc_info:
    service.delete_todo(999)

  assert exc_info.value.todo_id == 999
  repository.delete.assert_not_called()