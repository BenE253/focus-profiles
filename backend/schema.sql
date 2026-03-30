-- ============================================================
-- Focus Profiles — Supabase Database Schema
-- ============================================================
-- HOW TO USE:
--   1. Go to your Supabase dashboard
--   2. Click "SQL Editor" in the left sidebar
--   3. Paste this entire file and click "Run"
--
-- Run this once when setting up the project.
-- If you need to reset, run the DROP statements at the bottom first.
-- ============================================================


-- ─── contexts ────────────────────────────────────────────────
-- GTD contexts: where/how you do a task (@work, @phone, @home, etc.)
create table contexts (
  id         uuid primary key default gen_random_uuid(),
  user_id    uuid references auth.users not null,
  name       text not null,
  created_at timestamptz default now()
);

-- Row Level Security: users can only see/edit their own rows
alter table contexts enable row level security;
create policy "Users manage their own contexts"
  on contexts for all
  using (auth.uid() = user_id);


-- ─── projects ────────────────────────────────────────────────
-- Projects group related tasks (e.g. "Launch blog", "Home renovation")
create table projects (
  id         uuid primary key default gen_random_uuid(),
  user_id    uuid references auth.users not null,
  name       text not null,
  created_at timestamptz default now()
);

alter table projects enable row level security;
create policy "Users manage their own projects"
  on projects for all
  using (auth.uid() = user_id);


-- ─── focus_profiles ──────────────────────────────────────────
-- Named context modes: "At Work", "Home", "Between Meetings", etc.
-- context_ids is an array of context UUIDs that are visible when this profile is active.
create table focus_profiles (
  id          uuid primary key default gen_random_uuid(),
  user_id     uuid references auth.users not null,
  name        text not null,
  context_ids uuid[] default '{}',
  created_at  timestamptz default now()
);

alter table focus_profiles enable row level security;
create policy "Users manage their own profiles"
  on focus_profiles for all
  using (auth.uid() = user_id);


-- ─── tasks ───────────────────────────────────────────────────
-- Core entity. status values: inbox | active | waiting | someday | done
-- energy values: low | medium | high
create table tasks (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid references auth.users not null,
  title         text not null,
  notes         text,
  status        text not null default 'inbox',
  next_action   boolean not null default false,
  project_id    uuid references projects(id) on delete set null,
  energy        text,
  time_estimate integer,        -- in minutes
  due_date      date,
  created_at    timestamptz default now(),
  updated_at    timestamptz default now()
);

alter table tasks enable row level security;
create policy "Users manage their own tasks"
  on tasks for all
  using (auth.uid() = user_id);


-- ─── task_contexts ───────────────────────────────────────────
-- Join table: a task can belong to many contexts, a context can tag many tasks.
-- ON DELETE CASCADE means removing a task or context also removes these rows.
create table task_contexts (
  task_id    uuid references tasks(id) on delete cascade,
  context_id uuid references contexts(id) on delete cascade,
  primary key (task_id, context_id)
);

alter table task_contexts enable row level security;
-- Allow access if the user owns the task (contexts are indirectly scoped)
create policy "Users manage their own task_contexts"
  on task_contexts for all
  using (
    exists (
      select 1 from tasks
      where tasks.id = task_contexts.task_id
        and tasks.user_id = auth.uid()
    )
  );


-- ============================================================
-- To reset and start fresh, run these in order:
--   drop table if exists task_contexts cascade;
--   drop table if exists tasks cascade;
--   drop table if exists focus_profiles cascade;
--   drop table if exists projects cascade;
--   drop table if exists contexts cascade;
-- ============================================================
