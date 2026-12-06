from tests.conftest import client

def test_list_tasks_empty():
    r = client.get("/api/v1/tasks")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
