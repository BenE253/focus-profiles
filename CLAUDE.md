# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Focus Profiles** is a mobile-first, web-based GTD (Getting Things Done) task management app. The central concept is **Focus Profiles** — manually switchable context modes (similar to iPhone Focus modes) that filter the task view to show only what's relevant to the user's current situation. Single-user initially.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python + FastAPI |
| Database / Auth | PostgreSQL via Supabase (also handles auth) |
| Frontend | React + Tailwind CSS (Vite) |
| Hosting | Vercel (frontend), Supabase (backend/DB) |
| AI (future) | Anthropic API |

## Running the App

```bash
# Backend — always run from project root
uvicorn backend.main:app --reload

# Frontend
cd frontend
npm run dev
```

## Environment Variables

All secrets live in a `.env` file at the project root. Never hardcode credentials.

```
SUPABASE_URL=...
SUPABASE_ANON_KEY=...
```

Frontend env vars use the `VITE_` prefix (e.g. `VITE_SUPABASE_URL`).

## Project Structure

```
focus-profiles/
├── CLAUDE.md
├── backend/
│   ├── main.py          # FastAPI app entry point
│   ├── models.py        # SQLAlchemy or Supabase ORM models
│   ├── schemas.py       # Pydantic v2 request/response schemas
│   ├── database.py      # Supabase client setup
│   └── routers/         # One file per resource (tasks, profiles, etc.)
├── frontend/
│   ├── src/
│   │   ├── components/  # PascalCase filenames
│   │   ├── pages/       # PascalCase filenames
│   │   ├── hooks/       # camelCase filenames
│   │   └── lib/         # camelCase filenames (API client, helpers)
│   └── package.json
└── README.md
```

## Core Data Models

### Task
The central entity. Fields:
- `title` (str)
- `notes` (str, optional)
- `status`: `inbox` | `active` | `waiting` | `someday` | `done`
- `next_action` (bool)
- `project` (FK, optional)
- `contexts` (many-to-many)
- `energy`: `low` | `medium` | `high`
- `time_estimate` (int, minutes)
- `due_date` (optional)
- `created_at`, `updated_at`

### FocusProfile
Named context modes (e.g. "At Work", "Home", "Between Meetings"). Belongs to user. Controls which contexts are shown in the task list.

### Context
GTD contexts: `@work`, `@phone`, `@home`, `@errand`, `@computer`. Many-to-many with tasks.

### Project
Groups related tasks. Belongs to user.

### User
Managed entirely by Supabase Auth — do not build custom auth logic.

## API Conventions

- All routes prefixed with `/api/v1/`
- Use **Pydantic v2** for all schemas
- All database access goes through the Supabase client — avoid raw SQL unless necessary
- Backend entry point: `backend/main.py`

## Frontend Conventions

- **Mobile-first** responsive design (375px base width)
- Component files: `PascalCase.tsx`
- Utility/hook files: `camelCase.ts`
- Keep components under ~150 lines; split if larger
- Accent color: `#534AB7` (deep indigo/purple) for CTAs, active states, next-action indicators

## UI Layout

- **Bottom navigation bar** (persistent): Context | Inbox (with unprocessed badge) | Search | Overview
- **Context picker**: bottom sheet overlay — does not navigate away
- **FAB** (floating action button): on task list, triggers quick-add modal

## Phase 1 MVP — Build These First

1. Supabase auth (sign up + log in)
2. Quick-add task modal — title only, lands in `inbox` status
3. Inbox view — list unprocessed tasks with triage flow (assign project, context, energy, next-action flag)
4. Focus Profile switcher — horizontal pill row; filters task list to relevant contexts
5. Task list view — grouped into "Next Actions" and "Waiting For"
6. Basic task operations — complete, edit, delete

Do not build anything outside Phase 1 until these are complete.

## Developer Context

The developer is a physician and hobbyist programmer with intermediate Python skills and beginner-level React/SQL. Follow these guidelines:

- Prefer **clear, well-commented code** over clever abstractions
- When introducing a new pattern or library, add a brief inline comment explaining what it does and why
- Avoid unnecessary complexity in Phase 1
- When in doubt, choose the simpler solution
