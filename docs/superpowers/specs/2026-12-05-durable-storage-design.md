# Durable storage design

## Goal

Replace serverless-unsafe file and process-memory persistence with Neon Postgres while preserving local development and existing seed content.

## Decisions

- Use the Vercel Marketplace Neon integration and the `@neondatabase/serverless` driver.
- Initialize the database lazily; builds and local development continue to work when `DATABASE_URL` is absent.
- Production paths use Postgres when configured. File/in-memory storage remains an explicit local fallback only.
- Keep bundled confession seed records read-only in code. Runtime confessions, contacts, reactions, course leads, OTPs, and task logs are database records.
- Use parameterized SQL only and hash OTP codes before storage.
- Create tables with idempotent SQL at application startup through a guarded initialization helper, so no secret or migration credential is added to the repository.
- Do not delete existing JSON data until the new read/write path is verified in production.

## Rollout

1. Add the Neon driver and a lazy database helper.
2. Add schema initialization and repository functions for OTPs and course leads.
3. Add repository functions for confessions, contacts, reactions, and task logs while retaining local fallback behavior.
4. Add tests for database-mode selection, SQL safety, OTP expiry/attempt limits, and lead upsert behavior.
5. Deploy and verify the public course-auth and confession flows without exposing `DATABASE_URL`.
6. Keep the old JSON files as a recoverable export until the database has passed a full observation window.

## Non-goals

- No change to public API shapes.
- No automatic deletion of legacy data.
- No migration of static articles or image assets into Postgres.
