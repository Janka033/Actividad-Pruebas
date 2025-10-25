from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient

from app.api import create_app
from app.repository import InMemoryTaskRepository

UTC = timezone.utc


def test_api_endpoints_happy_path():
    repo = InMemoryTaskRepository()
    app = create_app(repo)
    client = TestClient(app)

    # Crear algunas tareas
    r1 = client.post("/tasks", json={
        "title": "Comprar pan",
        "priority": 3,
        "tags": ["home"],
        "estimated_minutes": 10,
        "due_date": (datetime.now(UTC) + timedelta(hours=4)).isoformat()
    })
    assert r1.status_code == 201
    t1 = r1.json()

    r2 = client.post("/tasks", json={
        "title": "Preparar informe",
        "priority": 5,
        "tags": ["work"],
        "estimated_minutes": 60
    })
    assert r2.status_code == 201

    # Recomendación: debería devolver alguna tarea pendiente
    rec = client.get("/tasks/recommendation")
    assert rec.status_code == 200
    data = rec.json()
    assert data is None or "title" in data

    # Conflictos: crear solape intencional
    start = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    end = start + timedelta(minutes=30)
    client.post("/tasks", json={
        "title": "Bloque",
        "priority": 2,
        "tags": ["time"],
        "estimated_minutes": 30,
        "start_time": start.isoformat(),
        "end_time": end.isoformat()
    })

    req_start = start + timedelta(minutes=15)
    req_end = req_start + timedelta(minutes=30)
    chk = client.post("/schedule/conflicts", json={
        "start_time": req_start.isoformat(),
        "end_time": req_end.isoformat()
    })
    assert chk.status_code == 200
    body = chk.json()
    assert body["conflicts_count"] >= 1
    assert body["suggestion"] is None or len(body["suggestion"]) == 2

    # Búsqueda con filtros y paginación
    search = client.get("/tasks/search", params={
        "tags": "home,work",
        "sort_by": "score",
        "sort_dir": "desc",
        "page": 1,
        "page_size": 2
    })
    assert search.status_code == 200
    search_json = search.json()
    assert "total" in search_json and "items" in search_json

    # Reporte de productividad
    rep = client.get("/reports/productivity")
    assert rep.status_code == 200
    rep_json = rep.json()
    assert "total_completed" in rep_json
