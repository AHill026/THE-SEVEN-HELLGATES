# Supabase — THE SEVEN HELLGATES

The connected Supabase project is `THE-SEVEN-HELLGATES` (project ref is managed in the Supabase dashboard; no secrets belong in this repository).

The Godot game client belongs in GitHub, not Postgres. Supabase is reserved for authenticated player identity, save slots, progression, inventory, and settings.

Current state: no database migrations, tables, or policies are included in this change. Do not store service-role/secret keys in Godot resources, project settings, or committed files. A Godot client must use a publishable/anon key only with properly designed RLS policies; privileged writes belong behind authenticated server-side functions. Design and approve the save/progression schema and RLS policies before applying the first migration.

The connected Supabase project currently has no public tables or migrations, so this import intentionally leaves its database unchanged.
