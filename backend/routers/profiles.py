"""
routers/profiles.py — Focus Profile endpoints

A Focus Profile is a named context mode (e.g. "At Work", "Home").
It stores a list of context_ids; when active, the task list is filtered
to only show tasks that belong to at least one of those contexts.

Endpoints:
    GET    /api/v1/profiles       — list all profiles for the current user
    POST   /api/v1/profiles       — create a new profile
    PATCH  /api/v1/profiles/{id}  — rename or update context_ids
    DELETE /api/v1/profiles/{id}  — delete a profile
"""

from fastapi import APIRouter, Depends, HTTPException
from backend.database import get_current_user
from backend.schemas import FocusProfileCreate, FocusProfileOut

router = APIRouter(tags=["Focus Profiles"])


@router.get("/profiles", response_model=list[FocusProfileOut])
def list_profiles(current_user: dict = Depends(get_current_user)):
    """Return all focus profiles for the current user."""
    client = current_user["client"]
    result = client.table("focus_profiles").select("*").execute()
    return result.data


@router.post("/profiles", response_model=FocusProfileOut, status_code=201)
def create_profile(
    body: FocusProfileCreate,
    current_user: dict = Depends(get_current_user),
):
    """Create a new focus profile."""
    client = current_user["client"]
    user_id = current_user["user_id"]

    result = client.table("focus_profiles").insert({
        "user_id": user_id,
        "name": body.name,
        "context_ids": body.context_ids,
    }).execute()

    return result.data[0]


@router.patch("/profiles/{profile_id}", response_model=FocusProfileOut)
def update_profile(
    profile_id: str,
    body: FocusProfileCreate,
    current_user: dict = Depends(get_current_user),
):
    """Update a profile's name or context_ids."""
    client = current_user["client"]

    updates = body.model_dump(exclude_none=True)
    result = client.table("focus_profiles").update(updates).eq("id", profile_id).execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    return result.data[0]


@router.delete("/profiles/{profile_id}", status_code=204)
def delete_profile(
    profile_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Delete a focus profile."""
    client = current_user["client"]
    client.table("focus_profiles").delete().eq("id", profile_id).execute()
