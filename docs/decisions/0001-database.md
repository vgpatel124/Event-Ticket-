# 0001: SQLite locally, PostgreSQL in production

- **Status:** accepted
- **Date:** 12 December 2026

## Context

The assessment asks for a real, persistent database, not an in-memory one. SQLite needs no setup, so it suits local development and fast tests. The live app runs on Vercel, where a function cannot keep a file between requests, so a SQLite database would lose its data.

## Decision

- **Local development and the default test run** use a SQLite file.
- **Production** uses PostgreSQL on Neon.
- **CI runs the whole backend suite on both.** The tests are the same; setting `TEST_DATABASE_URL` gives each test its own PostgreSQL database.
- **The app connects through Neon's pooled URL** with `DATABASE_POOL=serverless`. The app then keeps no connections of its own and turns off prepared statements, because Neon's pooler (PgBouncer in transaction mode) already shares connections between function instances.
- **Migrations use Neon's direct URL**, as Neon recommends, and run only in GitHub Actions. They never run in the Vercel build.

Everything is chosen with environment variables. The code has no "am I on Vercel" check.

## Consequences

- Every query has to work on both databases, so SQL goes through SQLAlchemy and the PostgreSQL CI job catches differences.
- SQLite-only settings (`PRAGMA foreign_keys`, `busy_timeout`) are applied only to SQLite connections.
- With the serverless setting, each request opens a new connection to Neon's pooler. That costs a little time per request, but idle function instances never hold connections open.
- Migrations must be backward compatible, because the old code keeps running until Vercel promotes the new version. See [Migration rules](../DEPLOYMENT.md#migration-rules).

## Alternatives considered

- **SQLite everywhere:** needs a host with a persistent disk. Vercel does not offer one for functions.
- **PostgreSQL everywhere:** closer to production, but every developer and reviewer would need a running PostgreSQL server.
- **The app's own connection pool in production:** every function instance would hold its own idle connections on top of Neon's pooler.
