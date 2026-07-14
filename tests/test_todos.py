import pytest
from fastapi.testclient import TestClient

from core.exceptions import TodoNotFoundError
from dependencies import get_todo_service
from main import app
from schemas.todo import Todo, TodoCreate, TodoUpdate

class FakeTodoService:
  def __init__(self):
    self.todos: dict[int, Todo] = {}
    self.next_id = 1

  def get_todos(self) -> list[Todo]:
    return list(self.todos.values())
  
  def get_todo(self, todo_id: int) -> Todo:
    todo = self.todos.get(todo_id)

    if todo is None:
      raise TodoNotFoundError(todo_id)
    
    return todo
  
  def create_todo(self, payload: TodoCreate) -> Todo:
    todo = Todo(
      id=self.next_id,
      done=False,
      **payload.model_dump(),
    )

    self.todos[todo.id] = todo
    self.next_id += 1

    return todo
  
  def update_todo(
      self,
      todo_id: int,
      payload: TodoUpdate,
  ) -> Todo:
    todo = self.get_todo(todo_id)

    update_data = payload.model_dump(exclude_unset=True)

    updated_todo = todo.model_copy(
      update=update_data,
    )

    self.todos[todo_id] = updated_todo
    
    return updated_todo
  
  def delete_todo(self, todo_id: int) -> None:
    self.get_todo(todo_id)
    del self.todos[todo_id]


@pytest.fixture
def fake_todo_service() -> FakeTodoService:
  return FakeTodoService()

@pytest.fixture
def client(
  fake_todo_service: FakeTodoService,
):
  def override_todo_service() -> FakeTodoService:
    return fake_todo_service
  
  app.dependency_overrides[get_todo_service] = (
    override_todo_service
  )

  with TestClient(app) as test_client:
    yield test_client

  app.dependency_overrides.pop(
    get_todo_service,
    None,
  )

def test_create_todo(client: TestClient):
  response = client.post(
    "/todos",
    json={
      "title": "pytest 공부",
      "description": "Todo 생성 테스트",
      "priority": 3
    }
  )

  assert response.status_code == 201

  body = response.json()

  assert body == {
    "id": 1,
    "title": "pytest 공부",
    "description": "Todo 생성 테스트",
    "done": False,
    "priority": 3
  }

def test_get_todos(client: TestClient):
  client.post(
    "/todos/",
    json={
      "title": "첫 번째 Todo",
      "priority": 1,
    },
  )

  client.post(
    "/todos/",
    json={
      "title": "두 번째 Todo",
      "priority": 2,
    },
  )

  response = client.get("/todos/")

  assert response.status_code == 200

  body = response.json()

  assert len(body) == 2
  assert body[0]["id"] == 1
  assert body[0]["title"] == "첫 번째 Todo"
  assert body[1]["id"] == 2
  assert body[1]["title"] == "두 번째 Todo"

def test_get_todo(client: TestClient):
  client.post(
    "/todos/",
    json={
      "title": "조회할 Todo",
      "priority": 0,
    },
  )

  response = client.get("/todos/1")

  assert response.status_code == 200
  assert response.json()["title"] == "조회할 Todo"

def test_get_missing_todo(client: TestClient):
  response = client.get("/todos/999")

  assert response.status_code == 404
  assert response.json() == {
    "code": "TODO_NOT_FOUND",
    "message": "Todo 999 does not exist.",
  }

def test_update_todo(client: TestClient):
  client.post(
    "/todos/",
    json={
      "title": "수정 전 제목",
      "description": "기존 설명",
      "priority": 1,
    },
  )

  response = client.patch(
    "/todos/1",
    json={
      "done": True,
      "priority": 5,
    },
  )

  assert response.status_code == 200

  body = response.json()

  assert body["title"] == "수정 전 제목"
  assert body["description"] == "기존 설명"
  assert body["done"] is True
  assert body["priority"] == 5

def test_delete_todo(client: TestClient):
  client.post(
    "/todos/",
    json={
      "title": "삭제할 Todo",
      "priority": 0,
    },
  )

  delete_response = client.delete("/todos/1")

  assert delete_response.status_code == 204
  assert delete_response.content == b""

  get_response = client.get("/todos/1")

  assert get_response.status_code == 404

def test_create_todo_validation_error(
    client: TestClient,
):
  response = client.post(
    "/todos/",
    json={
      "title": "",
      "priority": 10,
    },
  )

  assert response.status_code == 422

  body = response.json()

  assert body["code"] == "VALIDATAION_ERROR"
  assert body["message"] == "Request validation failed."

  error_fields = {
    error["field"]
    for error in body["errors"]
  }

  assert "title" in error_fields
  assert "priority" in error_fields