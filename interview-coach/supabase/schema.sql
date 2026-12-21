-- Run this once in the Supabase SQL editor (Project -> SQL Editor -> New query).

create table if not exists public.sessions (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    role text,
    level text,
    resume_path text,
    overall_score real,
    created_at timestamptz not null default now()
);

create table if not exists public.answers (
    id uuid primary key default gen_random_uuid(),
    session_id uuid not null references public.sessions (id) on delete cascade,
    question text,
    topic text,
    answer_text text,
    clarity int,
    accuracy int,
    structure int,
    depth int,
    overall real,
    feedback text,
    ideal_answer text,
    strengths jsonb default '[]'::jsonb,
    missed_points jsonb default '[]'::jsonb,
    created_at timestamptz not null default now()
);

alter table public.sessions enable row level security;
alter table public.answers enable row level security;

create policy "own sessions" on public.sessions
    for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create policy "own answers" on public.answers
    for all using (exists (select 1 from public.sessions s where s.id = session_id and s.user_id = auth.uid()))
    with check (exists (select 1 from public.sessions s where s.id = session_id and s.user_id = auth.uid()));

-- Private bucket for resumes; each user can only touch files inside their own folder (<user_id>/...).
insert into storage.buckets (id, name, public) values ('resumes', 'resumes', false)
on conflict (id) do nothing;

create policy "own resumes" on storage.objects
    for all using (bucket_id = 'resumes' and (storage.foldername(name))[1] = auth.uid()::text)
    with check (bucket_id = 'resumes' and (storage.foldername(name))[1] = auth.uid()::text);
