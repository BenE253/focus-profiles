"""
database.py — Supabase client setup and FastAPI auth dependency

How auth works in this app:
- The frontend (Supabase Auth) gives the logged-in user a JWT access token.
- Every API request sends that token in the header: Authorization: Bearer <token>
- This file provides a FastAPI "dependency" (get_current_user) that:
    1. Extracts the token from the header
    2. Creates a Supabase client with the token attached
       (this makes Postgres Row Level Security enforce user data isolation)
    3. Validates the token by asking Supabase who it belongs to
    4. Returns the user_id and the configured client to the route handler
"""

import os
from dotenv import load_dotenv
from supabase import create_client, Client
from fastapi import HTTPException, Header

# Load variables from .env into os.environ
load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY")

if not SUPABASE_URL or not SUPABASE_ANON_KEY:
    raise RuntimeError(
        "Missing Supabase credentials. "
        "Copy .env.example to .env and fill in your values."
    )


def get_current_user(authorization: str = Header(...)) -> dict:
    """
    FastAPI dependency — call this with Depends(get_current_user) in any route
    that requires a logged-in user.

    Returns a dict with:
        - "user_id": the authenticated user's UUID
        - "client": a Supabase client pre-configured with their JWT
                    (so all DB queries are scoped by Row Level Security)
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authorization header must be 'Bearer <token>'")

    token = authorization.split(" ", 1)[1]

    # Create a fresh client for this request and attach the user's token.
    # postgrest.auth() sets the Authorization header on all DB queries,
    # which activates Supabase Row Level Security for this user.
    client: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
    client.postgrest.auth(token)

    # Validate the token by asking Supabase who it belongs to
    try:
        user_response = client.auth.get_user(token)
        user_id = user_response.user.id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return {"user_id": user_id, "client": client}
