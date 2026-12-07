-- Flashcards: tables and security for sync.
-- Paste this whole file into Supabase → SQL Editor → New query → Run.
-- Safe to run more than once.
--
-- Each row stores the app's own JSON in `data`, so the schema stays the same
-- when the app adds fields, and moving to another backend is a plain export.

create table if not exists public.cards (
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  key text not null,
  data jsonb not null,
  updated_at bigint not null,                       -- client time of the change (newest wins)
  server_updated_at timestamptz not null default clock_timestamp(),  -- pull cursor
  primary key (user_id, key)
);

create table if not exists public.reviews (
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  id text not null,
  data jsonb not null,
  server_updated_at timestamptz not null default clock_timestamp(),
  primary key (user_id, id)
);

create table if not exists public.settings (
  user_id uuid primary key default auth.uid() references auth.users on delete cascade,
  data jsonb not null,
  updated_at bigint not null,
  server_updated_at timestamptz not null default clock_timestamp()
);

create index if not exists cards_pull on public.cards (user_id, server_updated_at);
create index if not exists reviews_pull on public.reviews (user_id, server_updated_at);

-- Newest wins: ignore an update that is older than what is stored.
create or replace function public.keep_newest() returns trigger
language plpgsql as $$
begin
  if new.updated_at < old.updated_at then
    return null;
  end if;
  new.server_updated_at := clock_timestamp();
  return new;
end $$;

drop trigger if exists cards_keep_newest on public.cards;
create trigger cards_keep_newest before update on public.cards
  for each row execute function public.keep_newest();

drop trigger if exists settings_keep_newest on public.settings;
create trigger settings_keep_newest before update on public.settings
  for each row execute function public.keep_newest();

-- Row-level security: every user sees and changes only their own rows.
alter table public.cards enable row level security;
alter table public.reviews enable row level security;
alter table public.settings enable row level security;

drop policy if exists "own cards" on public.cards;
create policy "own cards" on public.cards for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

drop policy if exists "own reviews" on public.reviews;
create policy "own reviews" on public.reviews for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

drop policy if exists "own settings" on public.settings;
create policy "own settings" on public.settings for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
