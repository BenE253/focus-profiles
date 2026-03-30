"""
schemas.py — Pydantic v2 request/response schemas

Pydantic validates data coming into (and going out of) the API.
Each resource has up to three schema variants:
  - Create: fields required to create a new record
  - Update: same fields but all optional (for partial edits)
  - Out:    what we send back in responses (includes id, timestamps, etc.)
"""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


# ─── Task ────────────────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    """Minimum data needed to create a task. Only title is required —
    this powers the quick-add modal where friction should be zero."""
    title: str
    notes: Optional[str] = None
    status: str = "inbox"          # inbox | active | waiting | someday | done
    next_action: bool = False
    project_id: Optional[str] = None
    energy: Optional[str] = None   # low | medium | high
    time_estimate: Optional[int] = None  # minutes
    due_date: Optional[date] = None
    context_ids: list[str] = []    # list of context UUIDs


class TaskUpdate(BaseModel):
    """All fields optional — send only what you want to change."""
    title: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None
    next_action: Optional[bool] = None
    project_id: Optional[str] = None
    energy: Optional[str] = None
    time_estimate: Optional[int] = None
    due_date: Optional[date] = None
    context_ids: Optional[list[str]] = None


class TaskOut(BaseModel):
    """Full task representation returned in API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    title: str
    notes: Optional[str] = None
    status: str
    next_action: bool
    project_id: Optional[str] = None
    energy: Optional[str] = None
    time_estimate: Optional[int] = None
    due_date: Optional[date] = None
    context_ids: list[str] = []
    created_at: datetime
    updated_at: datetime


# ─── Context ─────────────────────────────────────────────────────────────────

class ContextCreate(BaseModel):
    """A GTD context, e.g. '@work', '@phone', '@errand'."""
    name: str


class ContextOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    name: str
    created_at: datetime


# ─── Project ─────────────────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    name: str


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    name: str
    created_at: datetime


# ─── Focus Profile ────────────────────────────────────────────────────────────

class FocusProfileCreate(BaseModel):
    """A named context mode, e.g. 'At Work', 'Home'.
    context_ids controls which GTD contexts are visible when this profile is active."""
    name: str
    context_ids: list[str] = []  # UUIDs of Context records


class FocusProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    name: str
    context_ids: list[str]
    created_at: datetime
