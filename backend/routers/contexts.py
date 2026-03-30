"""
routers/contexts.py — GTD Context endpoints

Contexts represent where or how you can do a task: @work, @phone, @home, etc.
They're used to tag tasks and to define which tasks a Focus Profile shows.

Endpoints:
    GET    /api/v1/contexts       — list all contexts for the current user
    POST   /api/v1/contexts       — create a new context
    DELETE /api/v1/contexts/{id}  — delete a context
"""

from fastapi import APIRouter, Depends
from backend.database import get_current_user
from backend.schemas import ContextCreate, ContextOut

router = APIRouter(tags=["Contexts"])


@router.get("/contexts", response_model=list[ContextOut])
def list_contexts(current_user: dict = Depends(get_current_user)):
    """Return all contexts for the current user."""
    client = current_user["client"]
    result = client.table("contexts").select("*").execute()
    return result.data


@router.post("/contexts", response_model=ContextOut, status_code=201)
def create_context(
    body: ContextCreate,
    current_user: dict = Depends(get_current_user),
):
    """Create a new context, e.g. '@work' or '@phone'."""
    client = current_user["client"]
    user_id = current_user["user_id"]

    result = client.table("contexts").insert({
        "user_id": user_id,
        "name": body.name,
    }).execute()

    return result.data[0]


@router.delete("/contexts/{context_id}", status_code=204)
def delete_context(
    context_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Delete a context. Existing task_contexts rows are removed via CASCADE."""
    client = current_user["client"]
    client.table("contexts").delete().eq("id", context_id).execute()
