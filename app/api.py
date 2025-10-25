from __future__ import annotations
from typing import Optional, List
from fastapi import FastAPI, Depends, Query, status, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from uuid import UUID

from app.repository import InMemoryTaskRepository
from app.services import TaskService
from app.models import TaskCreate, TaskUpdate, ConflictCheckRequest


def get_service(repo: InMemoryTaskRepository = Depends()):
    return TaskService(repo)


def create_app(repo: Optional[InMemoryTaskRepository] = None) -> FastAPI:
    app = FastAPI(title="Gestor de Tareas - Funcionalidades Avanzadas")
    _repo = repo or InMemoryTaskRepository()
    service = TaskService(_repo)

    @app.get("/")
    def root():
        # Redirige a la documentación interactiva
        return RedirectResponse(url="/docs", status_code=status.HTTP_307_TEMPORARY_REDIRECT)

    @app.post("/tasks", status_code=status.HTTP_201_CREATED)
    def create_task(payload: TaskCreate):
        t = service.create_task(payload)
        return JSONResponse(status_code=status.HTTP_201_CREATED, content=t.model_dump(mode="json"))

    @app.get("/tasks")
    def list_tasks():
        return service.list_tasks()

    @app.get("/tasks/recommendation")
    def recommend():
        t = service.recommend_next_task()
        if not t:
            return None
        return t

    @app.get("/tasks/search")
    def search(
        tags: Optional[str] = Query(default=None, description="Lista separada por comas"),
        sort_by: str = "score",
        sort_dir: str = "desc",
        page: int = 1,
        page_size: int = 10,
    ):
        tags_list: Optional[List[str]] = [t.strip() for t in tags.split(",")] if tags else None
        result = service.search_tasks(tags=tags_list, sort_by=sort_by, sort_dir=sort_dir, page=page, page_size=page_size)
        return result

    @app.get("/tasks/{task_id}")
    def get_task(task_id: UUID):
        t = service.get_task(task_id)
        if not t:
            raise HTTPException(status_code=404, detail="Task not found")
        return t

    @app.patch("/tasks/{task_id}")
    def update_task(task_id: UUID, payload: TaskUpdate):
        t = service.update_task(task_id, payload)
        if not t:
            raise HTTPException(status_code=404, detail="Task not found")
        return t

    @app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_task(task_id: UUID):
        ok = service.delete_task(task_id)
        if not ok:
            raise HTTPException(status_code=404, detail="Task not found")
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)

    @app.post("/schedule/conflicts")
    def conflicts(body: ConflictCheckRequest):
        conflicts, suggestion = service.check_conflicts_and_suggest(body.start_time, body.end_time)
        return {
            "conflicts_count": len(conflicts),
            "conflicts": [c.id for c in conflicts],
            "suggestion": [s.isoformat() for s in suggestion] if suggestion else None,
        }

    @app.get("/reports/productivity")
    def reports():
        return service.productivity_report()

    return app
