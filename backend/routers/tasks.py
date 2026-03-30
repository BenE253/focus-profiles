"""
routers/tasks.py — Task CRUD endpoints

All routes require a logged-in user (via the Depends(get_current_user) dependency).
The Supabase client returned by that dependency has the user's JWT attached,
so Row Level Security automatically limits queries to their own data.

Endpoints:
    GET    /api/v1/tasks              — list tasks (filterable by status)
    POST   /api/v1/tasks              — create a task
    PATCH  /api/v1/tasks/{id}         — update a task (partial edit)
    DELETE /api/v1/tasks/{id}         — delete a task
    POST   /api/v1/tasks/{id}/complete — mark a task as done
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from backend.database import get_current_user
from backend.schemas import TaskCreate, TaskUpdate, TaskOut

router = APIRouter(tags=["Tasks"])


@router.get("/tasks", response_model=list[TaskOut])
def list_tasks(
    status: str | None = None,   # optional filter, e.g. ?status=inbox
    current_user: dict = Depends(get_current_user),
):
    """Return all tasks for the current user, optionally filtered by status."""
    client = current_user["client"]

    query = client.table("tasks").select("*, task_contexts(context_id)")

    if status:
        query = query.eq("status", status)

    result = query.execute()
    tasks = _attach_context_ids(result.data)
    return tasks


@router.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(
    body: TaskCreate,
    current_user: dict = Depends(get_current_user),
):
    """Create a new task. Only title is required — great for the quick-add modal."""
    client = current_user["client"]
    user_id = current_user["user_id"]

    # Build the task row (everything except context_ids, which go in a join table)
    task_data = {
        "user_id": user_id,
        "title": body.title,
        "notes": body.notes,
        "status": body.status,
        "next_action": body.next_action,
        "project_id": body.project_id,
        "energy": body.energy,
        "time_estimate": body.time_estimate,
        "due_date": body.due_date.isoformat() if body.due_date else None,
    }

    result = client.table("tasks").insert(task_data).execute()
    task = result.data[0]

    # If context_ids were provided, insert them into the join table
    if body.context_ids:
        _set_task_contexts(client, task["id"], body.context_ids)

    task["context_ids"] = body.context_ids
    return task


@router.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(
    task_id: str,
    body: TaskUpdate,
    current_user: dict = Depends(get_current_user),
):
    """Partially update a task — send only the fields you want to change.
    Used by the inbox triage flow to assign project, context, energy, etc."""
    client = current_user["client"]

    # Build update dict from only the fields that were actually sent
    # model_dump(exclude_none=True) skips fields the caller left as None
    updates = body.model_dump(exclude_none=True)
    context_ids = updates.pop("context_ids", None)  # handle separately

    if updates:
        updates["updated_at"] = datetime.now(timezone.utc).isoformat()
        result = client.table("tasks").update(updates).eq("id", task_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Task not found")
        task = result.data[0]
    else:
        # No scalar fields changed — just fetch the current task
        result = client.table("tasks").select("*").eq("id", task_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Task not found")
        task = result.data[0]

    # Update context associations if provided
    if context_ids is not None:
        _set_task_contexts(client, task_id, context_ids)
        task["context_ids"] = context_ids
    else:
        # Fetch current context_ids so the response is complete
        ctx_result = client.table("task_contexts").select("context_id").eq("task_id", task_id).execute()
        task["context_ids"] = [row["context_id"] for row in ctx_result.data]

    return task


@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Delete a task. The join table rows are deleted automatically via CASCADE."""
    client = current_user["client"]
    client.table("tasks").delete().eq("id", task_id).execute()


@router.post("/tasks/{task_id}/complete", response_model=TaskOut)
def complete_task(
    task_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Mark a task as done. Convenience endpoint so the UI doesn't need to PATCH."""
    client = current_user["client"]

    result = (
        client.table("tasks")
        .update({"status": "done", "updated_at": datetime.now(timezone.utc).isoformat()})
        .eq("id", task_id)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=404, detail="Task not found")

    task = result.data[0]
    ctx_result = client.table("task_contexts").select("context_id").eq("task_id", task_id).execute()
    task["context_ids"] = [row["context_id"] for row in ctx_result.data]
    return task


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _set_task_contexts(client, task_id: str, context_ids: list[str]):
    """Replace all context associations for a task with the given list."""
    # Delete existing associations first
    client.table("task_contexts").delete().eq("task_id", task_id).execute()
    # Insert the new ones
    if context_ids:
        rows = [{"task_id": task_id, "context_id": cid} for cid in context_ids]
        client.table("task_contexts").insert(rows).execute()


def _attach_context_ids(tasks: list[dict]) -> list[dict]:
    """
    When selecting tasks with joined task_contexts, Supabase returns nested data.
    This flattens it into a simple context_ids list on each task.
    """
    for task in tasks:
        nested = task.pop("task_contexts", []) or []
        task["context_ids"] = [row["context_id"] for row in nested]
    return tasks
