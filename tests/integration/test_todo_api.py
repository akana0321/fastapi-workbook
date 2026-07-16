import pytest
from fastapi.testclient import TestClient


pytestmark = pytest.mark.integration


def test_todo_crud_with_real_database(
    api_client: TestClient,
):
  # 생성
  create_response = api_client.post(
    "/todos/",
    json={
      "title": "API 통합 테스트",
      "description": "실제 PostgreSQL 사용",
      "priority": 2,
    },
  )

  assert create_response.status_code == 201

  created_todo = create_response.json()

  assert created_todo == {
    "id": 1,
    "title": "API 통합 테스트",
    "description": "실제 PostgreSQL 사용",
    "done": False,
    "priority": 2,
  }

  todo_id = created_todo["id"]

  # 전체 조회
  list_response = api_client.get("/todos/")

  assert list_response.status_code == 200
  assert list_response.json() == [created_todo]

  # 부분 수정
  update_response = api_client.patch(
    f"/todos/{todo_id}",
    json={
      "done": True,
      "priority": 5,
    },
  )

  assert update_response.status_code == 200

  updated_todo = update_response.json()

  assert updated_todo == {
    "id": todo_id,
    "title": "API 통합 테스트",
    "description": "실제 PostgreSQL 사용",
    "done": True,
    "priority": 5,
  }

  # 단건 재조회
  get_response = api_client.get(
    f"/todos/{todo_id}"
  )

  assert get_response.status_code == 200
  assert get_response.json() == updated_todo

  # 삭제
  delete_response = api_client.delete(
    f"/todos/{todo_id}"
  )

  assert delete_response.status_code == 204
  assert delete_response.content == b""

  # 삭제 확인
  missing_response = api_client.get(
    f"/todos/{todo_id}"
  )

  assert missing_response.status_code == 404
  assert missing_response.json() == {
    "code": "TODO_NOT_FOUND",
    "message": (
      f"Todo {todo_id} does not exist."
    ),
  }

def test_validation_error_does_not_insert_todo(
    api_client: TestClient,
):
  response = api_client.post(
    "/todos/",
    json={
      "title": "",
      "priority": 10,
    },
  )

  assert response.status_code == 422
  assert response.json()["code"] == "VALIDATION_ERROR"

  list_response = api_client.get("/todos/")

  assert list_response.status_code == 200
  assert list_response.json() == []