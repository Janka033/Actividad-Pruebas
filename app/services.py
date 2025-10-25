from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Tuple

from app.models import Task, TaskCreate, TaskUpdate, PagedResult, ProductivityReport
from app.repository import InMemoryTaskRepository

UTC = timezone.utc


class TaskService:
    def __init__(self, repo: InMemoryTaskRepository) -> None:
        self._repo = repo

    def create_task(self, data: TaskCreate) -> Task:
        now = datetime.now(UTC)
        task = Task(
            title=data.title,
            priority=data.priority,
            tags=[t.strip() for t in data.tags],
            estimated_minutes=data.estimated_minutes,
            due_date=data.due_date,
            start_time=data.start_time,
            end_time=data.end_time,
            created_at=now,
            updated_at=now,
        )
        return self._repo.add(task)

    # CRUD helpers
    def list_tasks(self) -> list[Task]:
        return self._repo.list_all()

    def get_task(self, task_id) -> Optional[Task]:
        return self._repo.get(task_id)

    def update_task(self, task_id, update: TaskUpdate) -> Optional[Task]:
        t = self._repo.get(task_id)
        if not t:
            return None
        now = datetime.now(UTC)
        data = t.model_dump()
        if update.title is not None:
            data["title"] = update.title
        if update.priority is not None:
            data["priority"] = update.priority
        if update.tags is not None:
            data["tags"] = [s.strip() for s in update.tags]
        if update.estimated_minutes is not None:
            data["estimated_minutes"] = update.estimated_minutes
        if update.due_date is not None:
            data["due_date"] = update.due_date
        if update.start_time is not None:
            data["start_time"] = update.start_time
        if update.end_time is not None:
            data["end_time"] = update.end_time
        data["updated_at"] = now
        # Revalidar con Pydantic (incluye validadores de fin > inicio)
        new_t = Task(**data)
        self._repo.update(new_t)
        return new_t

    def delete_task(self, task_id) -> bool:
        return self._repo.delete(task_id)

    def complete_task(self, task_id) -> Optional[Task]:
        t = self._repo.get(task_id)
        if not t:
            return None
        now = datetime.now(UTC)
        t = t.model_copy(update={"completed": True, "completed_at": now, "updated_at": now})
        self._repo.update(t)
        return t

    def _score(self, task: Task, now: Optional[datetime] = None) -> float:
        if not now:
            now = datetime.now(UTC)
        # Base por prioridad
        base = task.priority
        # Urgencia: si hay due_date, aumentar score al acercarse o si está vencida
        urgency = 0.0
        if task.due_date:
            delta = (task.due_date - now).total_seconds() / 3600.0  # horas
            if delta <= 0:
                urgency = 5.0  # muy urgente, vencida
            else:
                urgency = min(4.0, 2.0 / (delta / 24.0 + 0.5))  # más cerca -> mayor
        return base + urgency

    def recommend_next_task(self) -> Optional[Task]:
        candidates = [t for t in self._repo.list_all() if not t.completed]
        if not candidates:
            return None
        candidates.sort(key=lambda t: self._score(t), reverse=True)
        return candidates[0]

    def check_conflicts_and_suggest(
        self, start: datetime, end: datetime
    ) -> Tuple[List[Task], Optional[Tuple[datetime, datetime]]]:
        conflicts = self._repo.find_overlapping(start, end, only_active=True)
        if not conflicts:
            return [], None
        # Sugerencia: mover bloque después del final del conflicto que termine más tarde
        latest_end = max(t.end_time for t in conflicts if t.end_time is not None)
        duration = end - start
        suggestion = (latest_end, latest_end + duration) if latest_end else None
        return conflicts, suggestion

    def search_tasks(
        self,
        tags: Optional[List[str]] = None,
        from_due: Optional[datetime] = None,
        to_due: Optional[datetime] = None,
        sort_by: str = "score",
        sort_dir: str = "desc",
        page: int = 1,
        page_size: int = 10,
    ) -> PagedResult[Task]:
        items = [t for t in self._repo.list_all()]
        if tags:
            tagset = set([t.strip() for t in tags])
            items = [t for t in items if tagset.intersection(set(t.tags))]
        if from_due:
            items = [t for t in items if t.due_date and t.due_date >= from_due]
        if to_due:
            items = [t for t in items if t.due_date and t.due_date <= to_due]

        # Ordenación
        reverse = sort_dir.lower() == "desc"
        if sort_by == "score":
            items.sort(key=lambda t: self._score(t), reverse=reverse)
        elif sort_by == "due_date":
            items.sort(key=lambda t: (t.due_date or datetime.max.replace(tzinfo=UTC)), reverse=reverse)
        else:
            items.sort(key=lambda t: t.created_at, reverse=reverse)

        total = len(items)
        start_idx = max(0, (page - 1) * page_size)
        end_idx = start_idx + page_size
        page_items = items[start_idx:end_idx]
        return PagedResult(items=page_items, total=total, page=page, page_size=page_size)

    def productivity_report(self) -> ProductivityReport:
        completed = [t for t in self._repo.list_all() if t.completed and t.completed_at]
        total_completed = len(completed)
        total_estimated = sum(t.estimated_minutes for t in completed)
        # Lead time: desde creación hasta completado
        if completed:
            lead_times = [
                (t.completed_at - t.created_at).total_seconds() / 60.0  # minutos
                for t in completed
                if t.completed_at
            ]
            avg_lead = sum(lead_times) / len(lead_times)
        else:
            avg_lead = None
        # Por semana ISO
        by_week = {}
        for t in completed:
            if not t.completed_at:
                continue
            year, week, _ = t.completed_at.isocalendar()
            key = f"{year}-W{week:02d}"
            by_week[key] = by_week.get(key, 0) + 1
        return ProductivityReport(
            total_completed=total_completed,
            total_estimated_minutes=total_estimated,
            average_lead_time_minutes=avg_lead,
            by_week=by_week,
        )
