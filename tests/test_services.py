from datetime import datetime, timedelta, timezone
import pytest

from app.services import TaskService
from app.repository import InMemoryTaskRepository
from app.models import TaskCreate, Task

UTC = timezone.utc


def dt(hours_from_now: int) -> datetime:
    return datetime.now(UTC) + timedelta(hours=hours_from_now)


@pytest.fixture()
def repo():
    return InMemoryTaskRepository()


@pytest.fixture()
def service(repo):
    return TaskService(repo)


def test_recommendation_picks_highest_score(service: TaskService):
    # Tarea A: prioridad alta pero sin urgencia
    service.create_task(TaskCreate(title="A", priority=5, tags=["work"], estimated_minutes=60))
    # Tarea B: prioridad media con vencimiento cercano -> más urgente
    service.create_task(
        TaskCreate(
            title="B",
            priority=3,
            tags=["home"],
            estimated_minutes=30,
            due_date=dt(2),
        )
    )
    # Tarea C: prioridad alta pero completada (no debe recomendarse)
    c = service.create_task(TaskCreate(title="C", priority=5, tags=["work"], estimated_minutes=45))
    service.complete_task(c.id)

    rec = service.recommend_next_task()
    assert rec is not None
    assert rec.title == "B"  # por urgencia vence pronto


def test_conflict_detection_and_suggestion(service: TaskService):
    # Creamos una tarea en un bloque de 10:00-11:00
    t1 = service.create_task(
        TaskCreate(
            title="Bloque",
            priority=3,
            tags=["time"],
            estimated_minutes=60,
            start_time=dt(1).replace(minute=0, second=0, microsecond=0),
            end_time=dt(2).replace(minute=0, second=0, microsecond=0),
        )
    )

    # Proponemos una nueva tarea que se solapa 10:30-11:30
    start = t1.start_time + timedelta(minutes=30)
    end = start + timedelta(minutes=60)

    conflicts, suggestion = service.check_conflicts_and_suggest(start, end)

    assert len(conflicts) == 1
    assert conflicts[0].id == t1.id
    # Sugerencia: empujar a después del conflicto existente
    assert suggestion is not None
    assert suggestion[0] == t1.end_time


def test_search_filter_pagination_and_sort(service: TaskService):
    base = datetime(2025, 1, 10, tzinfo=UTC)
    # Crear varias tareas con etiquetas y fechas
    service.create_task(TaskCreate(title="t1", priority=2, tags=["home"], estimated_minutes=20, due_date=base))
    service.create_task(TaskCreate(title="t2", priority=4, tags=["work"], estimated_minutes=30, due_date=base + timedelta(days=1)))
    service.create_task(TaskCreate(title="t3", priority=5, tags=["home","urgent"], estimated_minutes=15, due_date=base + timedelta(days=2)))
    service.create_task(TaskCreate(title="t4", priority=1, tags=["hobby"], estimated_minutes=45))

    # Filtrar por etiqueta 'home' y ordenar por score descendente
    result = service.search_tasks(tags=["home"], sort_by="score", sort_dir="desc", page=1, page_size=1)
    assert result.total == 2
    assert len(result.items) == 1
    assert result.items[0].title in {"t1", "t3"}

    # Pagina 2
    page2 = service.search_tasks(tags=["home"], sort_by="score", sort_dir="desc", page=2, page_size=1)
    assert page2.total == 2
    assert len(page2.items) == 1
    assert page2.items[0].title in {"t1", "t3"}
    assert page2.items[0].title != result.items[0].title


def test_reports_productivity(service: TaskService):
    now = datetime(2025, 1, 15, tzinfo=UTC)
    # Crear y completar dos tareas en semanas distintas
    t1 = service.create_task(TaskCreate(title="done1", priority=3, tags=["x"], estimated_minutes=30))
    t2 = service.create_task(TaskCreate(title="done2", priority=2, tags=["y"], estimated_minutes=45))
    # Completar en momentos distintos
    service._repo._tasks[t1.id] = service._repo._tasks[t1.id].model_copy(update={"completed": True, "completed_at": now})
    service._repo._tasks[t2.id] = service._repo._tasks[t2.id].model_copy(update={"completed": True, "completed_at": now + timedelta(days=7)})

    report = service.productivity_report()

    assert report.total_completed >= 2
    assert report.total_estimated_minutes >= 75
    assert "by_week" in report.model_fields
    assert len(report.by_week) >= 2
