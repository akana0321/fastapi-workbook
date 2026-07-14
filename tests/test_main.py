from fastapi.testclient import TestClient

from main import app


client = TestClient(app)

'''
TestClient
→ FastAPI app을 직접 호출
→ HTTP 형식의 Response 반환
→ pytest의 assert로 검증(assert는 조건이 참인지 검사)
'''

def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "FastAPI is running",
    }

def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
    }