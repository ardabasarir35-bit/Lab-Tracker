-- IMPORTANT: Before running, create ONLY the intended account under Authentication > Users.
-- Disable public account creation in Authentication > Providers > Email (Allow new users to sign up: OFF).
-- The policy below permits all authenticated accounts. If multiple users exist,
-- replace it with a user-ID allowlist policy.
grant usage on schema public to authenticated;
grant select on public.lab_excel_rows to authenticated;
drop policy if exists "lab_excel_rows_read_signed_in" on public.lab_excel_rows;
create policy "lab_excel_rows_read_signed_in"
on public.lab_excel_rows for select to authenticated
using (auth.uid() is not null);
-- Anonymous access stays revoked. Never grant access to anon.
