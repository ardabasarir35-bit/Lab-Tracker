-- Run in Supabase SQL Editor. Keep patient records private.
create table if not exists public.lab_excel_rows (
  sheet_name text not null,
  row_number integer not null,
  row_data jsonb not null,
  imported_at timestamptz not null default now(),
  primary key (sheet_name, row_number)
);
alter table public.lab_excel_rows enable row level security;
revoke all on public.lab_excel_rows from anon, authenticated;
grant select, insert, update, delete on public.lab_excel_rows to service_role;
-- No public read policy. Never embed service_role key in GitHub Pages.
