from __future__ import annotations
from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from app.models import Task


class InMemoryTaskRepository:
    def __init__(self) -> None:
        self._tasks: Dict[UUID, Task] = {}

    def add(self, task: Task) -> Task:
        self._tasks[task.id] = task
        return task

    def update(self, task: Task) -> Task:
        if task.id in self._tasks:
            self._tasks[task.id] = task
        return task

    def get(self, task_id: UUID) -> Optional[Task]:
        return self._tasks.get(task_id)

    def list_all(self) -> List[Task]:
        return list(self._tasks.values())

    def find_overlapping(self, start: datetime, end: datetime, only_active: bool = True) -> List[Task]:
        result: List[Task] = []
        for t in self._tasks.values():
            if only_active and t.completed:
                continue
            if t.start_time and t.end_time:
                if not (end <= t.start_time or start >= t.end_time):
                    result.append(t)
        return result

    def delete(self, task_id: UUID) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False
