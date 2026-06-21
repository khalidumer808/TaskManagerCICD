import pytest
from fastapi.testclient import TestClient
from main import app, tasks

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_tasks():
    """Reset the in-memory task list before every test so tests are isolated."""
    tasks.clear()
    yield
    tasks.clear()


# ── Test 1 ──────────────────────────────────────────────────────────────────
def test_health():
    """GET /health should return 200 and {"status": "ok"}."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ── Test 2 ──────────────────────────────────────────────────────────────────
def test_create_task():
    """POST /tasks with a valid payload should return 201 and the created task."""
    payload = {"title": "Write unit tests", "done": False}
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Write unit tests"
    assert body["done"] is False


# ── Test 3 ──────────────────────────────────────────────────────────────────
def test_get_tasks_grows():
    """GET /tasks should return a list that grows after a task is created."""
    # Initially empty
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []

    # Create one task
    client.post("/tasks", json={"title": "Buy groceries"})

    # List should now contain exactly one entry
    response = client.get("/tasks")
    assert response.status_code == 200
    task_list = response.json()
    assert len(task_list) == 1
    assert task_list[0]["title"] == "Buy groceries"


# ── Test 4 ──────────────────────────────────────────────────────────────────
def test_create_task_empty_title_fails():
    """POST /tasks with an empty title should return 400."""
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 400
    assert "detail" in response.json()


# ── Test 5 (bonus failure case) ─────────────────────────────────────────────
def test_multiple_tasks_all_returned():
    """Creating several tasks should make GET /tasks return all of them."""
    titles = ["Task Alpha", "Task Beta", "Task Gamma"]
    for title in titles:
        client.post("/tasks", json={"title": title})

    response = client.get("/tasks")
    assert response.status_code == 200
    returned_titles = [t["title"] for t in response.json()]
    for title in titles:
        assert title in returned_titles
