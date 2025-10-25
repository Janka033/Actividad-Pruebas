from uuid import UUID
from fastapi.testclient import TestClient

from app.api import create_app
from app.repository import InMemoryTaskRepository


def test_crud_endpoints():
    repo = InMemoryTaskRepository()
    app = create_app(repo)
    client = TestClient(app)

    # CREATE
    create_resp = client.post("/tasks", json={
        "title": "Tarea CRUD",
        "priority": 4,
        "tags": ["test"],
        "estimated_minutes": 25
    })
    assert create_resp.status_code == 201
    created = create_resp.json()
    tid = created["id"]

    # READ: list
    list_resp = client.get("/tasks")
    assert list_resp.status_code == 200
    tasks = list_resp.json()
    assert any(t["id"] == tid for t in tasks)

    # READ: get by id
    get_resp = client.get(f"/tasks/{tid}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Tarea CRUD"

    # UPDATE: change title and priority
    patch_resp = client.patch(f"/tasks/{tid}", json={
        "title": "Tarea CRUD Editada",
        "priority": 5
    })
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["title"] == "Tarea CRUD Editada"
    assert updated["priority"] == 5

    # DELETE
    del_resp = client.delete(f"/tasks/{tid}")
    assert del_resp.status_code == 204

    # READ: get by id should be 404 now
    get_after_del = client.get(f"/tasks/{tid}")
    assert get_after_del.status_code == 404
