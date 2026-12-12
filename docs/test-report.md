# Test report

Generated on 12 December 2026 from commit `671b018` on `main`. The same commands run in CI on every push and pull request (`.github/workflows/ci.yml`), and CI fails if backend coverage drops below 90%.

## Summary

| Suite | Tests | Result | Coverage |
|---|---|---|---|
| Backend unit (services with in-memory fakes and a fake clock) | 93 | all passed | |
| Backend integration (HTTP via TestClient, temp SQLite file or Postgres database per test) | 148 | all passed | |
| **Backend total** | **241** | **all passed** | **99% statements and branches** |
| **Frontend** (Vitest, React Testing Library, MSW) | **108** | **all passed** | **96.95% statements, 93.46% branches** |

The backend suite also runs on PostgreSQL (`TEST_DATABASE_URL=postgresql://... uv run pytest`, and the `Backend on PostgreSQL` CI job): 239 passed, 2 skipped. The skipped tests check SQLite-only settings (`PRAGMA foreign_keys`, `busy_timeout`) that PostgreSQL does not need.

## Backend

```bash
cd backend
uv run pytest --cov=app --cov=scripts --cov-report=term-missing
```

```
241 passed, 1 warning in 9.41s

Name                         Stmts   Miss Branch BrPart  Cover   Missing
------------------------------------------------------------------------
app/api/deps.py                 40      2      0      0    95%   25-26
app/api/error_handlers.py       44      0      0      0   100%
app/api/health.py                9      0      0      0   100%
app/auth/dependencies.py        17      0      4      0   100%
app/auth/router.py              21      0      0      0   100%
app/auth/schemas.py             30      0      2      0   100%
app/auth/service.py             48      0     12      0   100%
app/bookings/repository.py      23      0      0      0   100%
app/bookings/router.py          20      0      0      0   100%
app/bookings/schemas.py         25      0      0      0   100%
app/bookings/service.py         67      0     22      0   100%
app/core/clock.py               11      0      0      0   100%
app/core/config.py              33      1      4      0    97%   76
app/core/security.py            16      0      2      0   100%
app/core/tokens.py              37      0      2      0   100%
app/core/transaction.py          2      0      0      0   100%
app/db/base.py                   3      0      0      0   100%
app/db/models.py                53      0      0      0   100%
app/db/session.py               27      0      4      0   100%
app/db/types.py                 15      0      4      0   100%
app/domain/enums.py             12      0      0      0   100%
app/domain/errors.py            33      0      0      0   100%
app/events/criteria.py          23      0      4      0   100%
app/events/repository.py        73      0     16      0   100%
app/events/router.py            33      0      0      0   100%
app/events/schemas.py           57      0      6      0   100%
app/events/service.py           66      0     10      0   100%
app/main.py                     33      0      0      0   100%
app/users/repository.py         16      0      0      0   100%
scripts/seed_admin.py           36      2      4      1    92%   51, 55
scripts/seed_demo.py            68      5      4      1    92%   104-106, 114, 118
------------------------------------------------------------------------
TOTAL                          991     10    100      2    99%
```

The one warning comes from Starlette's TestClient about a future `httpx` change and does not affect results.

The uncovered lines are the production database session factory (tests swap in their own), the `get_settings` cache helper, the command-line entry points of the two seed scripts (their logic is tested through their `run` functions), and the demo seed's message when the demo admin email already belongs to a normal user.

### What the backend tests prove

| Area | Test files |
|---|---|
| Registration, login, JWT, current user, admin guard | `unit/test_auth_service_*.py`, `unit/test_token_service.py`, `integration/test_auth_*.py`, `integration/test_admin_guard.py` |
| Login timing does not reveal whether an email exists | `unit/test_auth_service_timing.py` |
| Admin seed is idempotent | `integration/test_seed_admin.py` |
| Demo seed: test admin and user can log in, passwords hashed, sample events, safe to re-run | `integration/test_seed_demo.py` |
| Hosted `postgres://` URLs use the psycopg driver | `unit/test_database_url.py` |
| `DATABASE_POOL`: serverless keeps no idle connections and no prepared statements, unknown values rejected | `unit/test_database_pool.py` |
| Event create, read, update, soft delete, add seats | `unit/test_event_service_*.py`, `integration/test_events_*.py` |
| Search by name, venue, category, date range, price range, combined, edge cases, `/search` route order | `integration/test_events_search_text.py`, `test_events_search_ranges.py`, `test_events_search_edges.py` |
| Booking, price snapshot, invalid counts, sold out, past events | `unit/test_booking_service_*.py`, `integration/test_bookings_create.py`, `test_bookings_rejections.py` |
| Atomic seat decrement with a stale read (no overselling) and rollback after a failure | `unit/test_booking_service_atomic.py`, `integration/test_bookings_atomic.py` |
| Cancellation: owner only, once only, seats returned exactly once, not after start | `unit/test_booking_service_cancel.py`, `integration/test_bookings_cancel.py` |
| Database CHECK constraints, foreign keys, unique keys | `integration/test_event_constraints.py`, `test_booking_constraints.py`, `test_database.py` |
| Error body shape for 404, 405, 422 and 500, CORS | `integration/test_hardening.py`, `unit/test_error_mapping.py` |

## Frontend

```bash
cd frontend
npm run test:coverage
```

```
Test Files  20 passed (20)
     Tests  108 passed (108)

Statements   : 96.95% ( 701/723 )
Branches     : 93.46% ( 372/398 )
Functions    : 95.84% ( 277/289 )
Lines        : 97.25% ( 673/692 )
```

| Area | Statements | Branches |
|---|---|---|
| `src/api` (typed client, 401 handling) | 97.8% | 93.3% |
| `src/app` (routes, guards, query client, status pages) | 95.0% | 100% |
| `src/components` (layout, theme, UI kit) | 93.1% | 91.4% |
| `src/features/auth` | 98.8% | 91.4% |
| `src/features/events` | 97.4% | 97.9% |
| `src/features/bookings` | 97.1% | 96.4% |
| `src/features/admin` | 97.1% | 88.7% |

`src/main.tsx`, `src/App.tsx` and `src/api/config.ts` are excluded from coverage: they only mount the browser router and read `VITE_API_URL`, and every test renders the same routes through a memory router.

### What the frontend tests prove

| Area | Test files |
|---|---|
| Session restore, splash, expiry logout, cross-tab logout, 401 logout, return to the page you wanted | `features/auth/session.test.tsx`, `session.unit.test.ts` |
| Login and register forms with inline errors | `features/auth/pages.test.tsx` |
| Route guards, 403 and 404 pages, lazy admin routes, route errors | `app/routing.test.tsx`, `app/pages/RouteError.test.tsx` |
| Dashboard, search, filters stored in the URL, mobile filter panel, loading, empty and error states | `features/events/EventsPage.test.tsx`, `filters.test.ts`, `format.test.ts` |
| Booking dialog, total price, sold out and started events, double click sends one request | `features/bookings/BookingDialog.test.tsx` |
| My Bookings tabs, cancel flow, keyboard tabs | `features/bookings/MyBookingsPage.test.tsx`, `BookingTabs.test.tsx`, `rules.test.ts` |
| Admin create, edit, delete with confirm, add seats, validation | `features/admin/admin.test.tsx`, `eventFormRules.test.ts` |
| Dialog focus trap, Escape, focus return | `components/ui/Dialog.test.tsx` |
| Mobile menu, active links, admin links only for admins, dark mode | `components/layout/NavBar.test.tsx`, `components/theme/ThemeToggle.test.tsx` |

## Other checks in CI

- `ruff check`, `ruff format --check` and `mypy app scripts` on the backend
- `alembic upgrade head` followed by `alembic check`, so models and migrations never drift
- `oxlint --deny-warnings`, `tsc -b` and `vite build` on the frontend
- The production Docker image is built and must answer `GET /api/health`
