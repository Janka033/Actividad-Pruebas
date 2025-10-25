from __future__ import annotations
from datetime import datetime
from typing import Generic, List, Optional, Tuple, TypeVar, Dict
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, field_validator

T = TypeVar("T")


class PagedResult(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int


class Task(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str
    priority: int = Field(ge=1, le=5)
    tags: List[str] = []
    estimated_minutes: int = Field(ge=1)
    due_date: Optional[datetime] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    completed: bool = False
    completed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())

    @field_validator("end_time")
    @classmethod
    def end_after_start(cls, v: Optional[datetime], info):
        start = info.data.get("start_time")
        if v and start and v <= start:
            raise ValueError("end_time debe ser posterior a start_time")
        return v


class TaskCreate(BaseModel):
    title: str
    priority: int = Field(ge=1, le=5)
    tags: List[str] = []
    estimated_minutes: int = Field(ge=1)
    due_date: Optional[datetime] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class ConflictCheckRequest(BaseModel):
    start_time: datetime
    end_time: datetime


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    tags: Optional[List[str]] = None
    estimated_minutes: Optional[int] = Field(default=None, ge=1)
    due_date: Optional[datetime] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class ProductivityReport(BaseModel):
    total_completed: int
    total_estimated_minutes: int
    average_lead_time_minutes: Optional[float]
    by_week: Dict[str, int]  # "YYYY-Www" -> completadas
