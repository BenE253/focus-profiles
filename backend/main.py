"""
main.py — FastAPI application entry point

Run the server with:
    uvicorn backend.main:app --reload

Then visit http://localhost:8000/docs to explore the API interactively.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import tasks, profiles, contexts

app = FastAPI(
    title="Focus Profiles API",
    description="GTD task management with switchable focus context modes.",
    version="0.1.0",
)

# ─── CORS ────────────────────────────────────────────────────────────────────
# CORS (Cross-Origin Resource Sharing) lets the frontend (running on a
# different port during dev) talk to this backend. In production, replace
# the localhost origins with your actual Vercel domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite dev server default port
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────────────────────
# Each router handles one resource. All routes are prefixed with /api/v1/.
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(profiles.router, prefix="/api/v1")
app.include_router(contexts.router, prefix="/api/v1")


@app.get("/")
def root():
    """Health check — confirms the server is running."""
    return {"status": "ok", "message": "Focus Profiles API is running."}
