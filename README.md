# Encore: Event Ticket Booking System

A full-stack event ticket booking system, built as a Test-Driven Development
(TDD) kata for a job assessment. Admins manage a catalogue of concerts,
conferences, sports and theatre events; users browse, search, book tickets and
cancel their bookings. Seats are the heart of the system, so every event is shown
as a **ticket-shaped card** with a tear line, a category stamp and a live
**seats meter**, and the backend guarantees that seats are never oversold, even
when two people book the last seat at the same moment.

> **Status:** complete and deployed. Auth, events (create, list, search, update,
> archive, add seats) and bookings (book, list mine, cancel) were built
> test-first (Red, then Green) and are covered by 241 passing backend tests at
> 99% coverage. The React frontend covers login and register, the events
> dashboard with search and filters, booking, My Bookings and an admin panel,
> with 108 passing tests at 97% coverage.

## Live demo

| | URL |
| --- | --- |
| App | https://encore-olive-omega.vercel.app |
| API | https://encore-api-xi.vercel.app |
| API docs (Swagger UI) | https://encore-api-xi.vercel.app/docs |

Log in with the [test accounts](#test-accounts) below. Both the frontend and the
backend run on Vercel, with the data in PostgreSQL on Neon. How it was deployed:
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

![The events dashboard: hero search, category chips and ticket-shaped event cards.](docs/screenshots/dashboard.jpg)

## Tech stack

**Backend**
- Python 3.12 + FastAPI (REST API, OpenAPI docs at `/docs`)
- SQLAlchemy 2.0 (typed ORM) + Alembic migrations
- SQLite file locally (not in-memory), PostgreSQL on Neon in production
- JWT authentication (PyJWT) + bcrypt password hashing
- Pydantic v2 + pydantic-settings for validation and configuration
- pytest + FastAPI TestClient for tests, ruff + mypy for lint and types, uv for packages

**Frontend**
- React 19 + TypeScript
- Vite (dev server + build)
- Tailwind CSS v4 (custom design tokens, dark mode)
- React Router v7 (route guards, lazy admin pages) + TanStack Query v5 (server state)
- Vitest + React Testing Library + MSW for tests, oxlint for lint

**Delivery**
- GitHub Actions CI: lint, types, tests with coverage on SQLite and on PostgreSQL 16, build, Docker image check
- Continuous deployment: a push to `main` goes live on Vercel only after CI and the database migration pass ([how it works](#cicd))
- Vercel for both apps, Neon PostgreSQL from the Vercel Marketplace

## Folder structure

```
event-ticket-booking-system/
├── .github/workflows/ci.yml   # CI, then production migrations and the deployment gate
├── CLAUDE.md                  # Rules the AI had to follow on every task
├── PLAN.md                    # Phase-by-phase plan
├── REQUIREMENTS.md            # Every assessment requirement, ticked with proof
├── PROMPTS.md                 # Chronological log of AI prompts used
├── README.md
├── docs/
│   ├── DEPLOYMENT.md          # CI/CD flow, secrets, migration rules, setup
│   ├── decisions/             # 0001-database.md: SQLite locally, PostgreSQL live
│   ├── test-report.md         # Full test report and what each test file proves
│   └── screenshots/           # UI screenshots referenced below
├── prompts/                   # Raw AI chat history, exactly as exported
├── backend/
│   ├── .env.example
│   ├── pyproject.toml         # + uv.lock, requirements.txt (generated for Vercel)
│   ├── vercel.json            # Sends every path to the FastAPI function
│   ├── Dockerfile             # Container image for any other host
│   ├── alembic/               # Migrations: users, events, bookings
│   ├── api/index.py           # Vercel entry point
│   ├── scripts/               # seed_demo.py, seed_admin.py, start.sh
│   ├── app/
│   │   ├── main.py                # create_app(): routers, error handlers, CORS
│   │   ├── core/                  # config, password hashing, JWT, clock, transactions
│   │   ├── db/                    # engine and session, models, UTC datetime type
│   │   ├── domain/                # domain errors and enums
│   │   ├── auth/                  # router, service, schemas, dependencies
│   │   ├── events/                # router, service, schemas, repository, search criteria
│   │   ├── bookings/              # router, service, schemas, repository
│   │   ├── users/                 # repository
│   │   └── api/                   # dependency wiring, error handlers, health check
│   └── tests/
│       ├── unit/                  # services with in-memory fakes and a fixed clock
│       └── integration/           # HTTP tests against a temp SQLite file or Postgres
└── frontend/
    ├── .env.example
    ├── package.json
    ├── vite.config.ts
    ├── vercel.json            # Vite output folder + rewrite every path to index.html
    ├── index.html             # + no-flash dark mode script
    └── src/
        ├── main.tsx
        ├── index.css          # Tailwind theme tokens, ticket notch mask, animations
        ├── api/               # typed API client (JWT attached, 401 logs out), error type
        ├── app/               # routes, providers, query client, 403/404/error pages
        ├── components/        # layout (AppShell, NavBar), theme toggle, UI kit
        │                      #   (Button, Dialog, TextField, SelectField, Toasts, ...)
        ├── features/
        │   ├── auth/          # session store, AuthProvider, guards, Login, Register
        │   ├── events/        # EventsPage, SearchPanel, EventCard, SeatsMeter, filters
        │   ├── bookings/      # BookingDialog, MyBookingsPage, BookingTabs, CancelDialog
        │   └── admin/         # ManageEventsPage, EventsTable, EventForm, dialogs
        └── test/              # MSW server, fixtures, render helpers
```

## API overview

Every events and bookings endpoint needs `Authorization: Bearer <token>`.

| Method | Path | Auth | Notes |
| ------ | ---- | ---- | ----- |
| POST | `/api/auth/register` | public | Creates a `user` account (never admin), 201 |
| POST | `/api/auth/login` | public | Returns token + user |
| GET | `/api/auth/me` | user | Current user, used to restore the session on reload |
| GET | `/api/events` | user | Upcoming events, soonest first |
| GET | `/api/events/search` | user | `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` (cents) |
| GET | `/api/events/{id}` | user | One event (admin edit form) |
| POST | `/api/events` | **admin** | Create an event, 201 |
| PUT | `/api/events/{id}` | **admin** | Update an event |
| DELETE | `/api/events/{id}` | **admin** | Archive (soft delete), 204; 409 if it has confirmed bookings |
| POST | `/api/events/{id}/add-seats` | **admin** | Atomic seat increment |
| POST | `/api/events/{id}/book` | user | Atomic seat decrement + booking with price snapshot, 201 |
| GET | `/api/bookings/me` | user | My bookings with event details |
| POST | `/api/bookings/{id}/cancel` | owner | Atomic cancel, seats returned exactly once |
| GET | `/api/health` | public | Health check |

### Errors

Every error has the same body, for example
`{ "error": "INSUFFICIENT_SEATS", "message": "Not enough seats are available for this booking." }`.

| Status | Error code | When |
| ------ | ---------- | ---- |
| 400 | `EVENT_ALREADY_STARTED` | Booking or cancelling after the event has started |
| 401 | `INVALID_CREDENTIALS` | Wrong email or password |
| 401 | `INVALID_TOKEN` | Missing, malformed or expired token |
| 403 | `ADMIN_REQUIRED` | A normal user calls an admin endpoint |
| 403 | `NOT_BOOKING_OWNER` | Cancelling someone else's booking |
| 404 | `EVENT_NOT_FOUND` / `BOOKING_NOT_FOUND` | Unknown or archived event, unknown booking |
| 404 / 405 | `NOT_FOUND` / `METHOD_NOT_ALLOWED` | Unknown URL or wrong method |
| 409 | `EMAIL_ALREADY_REGISTERED` | Email already used (any letter case) |
| 409 | `DUPLICATE_EVENT_CODE` | Event code already used |
| 409 | `INSUFFICIENT_SEATS` | More tickets than seats left |
| 409 | `BOOKING_ALREADY_CANCELLED` | Cancelling twice |
| 409 | `EVENT_HAS_BOOKINGS` | Deleting an event with confirmed bookings |
| 422 | `VALIDATION_ERROR` | Any schema failure, `date_from > date_to`, `min_price > max_price` |
| 422 | `INVALID_TICKET_COUNT` / `INVALID_SEAT_COUNT` | Fewer than 1 ticket or seat |
| 500 | `INTERNAL_ERROR` | Unexpected failure, with no internal details leaked |

### Key design decisions

- **Layers (SOLID):** router (HTTP only) -> service (every business rule) -> repository `Protocol` -> SQLAlchemy repository. Services depend on the protocols and a `Clock`, wired in `app/api/deps.py`, so unit tests swap in in-memory fakes. Domain errors are mapped to HTTP in one place, `app/api/error_handlers.py`.
- **Money in integer cents** everywhere (`ticket_price_cents`, `total_price_cents`), never floats. The UI shows US dollars.
- **Price snapshot:** a booking stores the unit and total price at booking time, so later price edits never change it.
- **No overselling:** booking runs `UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n`, checks one row changed, and inserts the booking in the same transaction. Tests prove a stale read is rejected, threaded bookings never oversell, and a failure after the decrement rolls everything back.
- **Cancel once:** `UPDATE bookings SET status = 'cancelled' WHERE id = :id AND status = 'confirmed'` returns seats only when one row changed.
- **Owner-only cancellation:** admins cannot cancel other people's bookings (my decision), so an event with confirmed bookings cannot be deleted until they are cancelled.
- **Soft delete:** archived events keep their booking history but disappear from lists, search and get-by-id.
- **The database enforces the rules too:** CHECK constraints on seats, prices and ticket counts, foreign keys, unique `events.code` and `users.email`. Integration tests insert bad rows directly and prove they are rejected.
- **Injected clock:** services never call `datetime.now()`, so "has this event started?" is deterministic in tests. All times are UTC.
- **SQLite locally, PostgreSQL in production:** Vercel functions cannot keep a file, so the live app uses Neon. All SQL goes through SQLAlchemy, and `TEST_DATABASE_URL` runs the whole suite on Postgres (CI does this on every push to `main` and every pull request). Full reasoning: [docs/decisions/0001-database.md](docs/decisions/0001-database.md).
- **Session:** the JWT is kept in `localStorage` for this assignment; in production an HttpOnly, Secure, SameSite cookie would be the better choice. The UI hides admin features, but the backend enforces every role check.

## CI/CD

```
push to main -> CI (tests on SQLite and PostgreSQL, frontend, Docker)
             -> migrations on Neon -> "Ready for production" -> Vercel promotes
```

Vercel builds both apps on every push to `main`, but holds the new version back
until all five required GitHub checks pass. If a test or the migration fails, the
old version stays live. Other branches only get preview deployments.

| Job | Runs on |
| --- | ------- |
| Backend (lint, types, tests), on SQLite | push to `main`, pull requests |
| Backend on PostgreSQL | push to `main`, pull requests |
| Frontend (lint, tests, build) | push to `main`, pull requests |
| Backend Docker image | push to `main`, pull requests |
| Migrate production database | push to `main`, after the four jobs above pass |
| Ready for production | push to `main`, passes only if all of the above passed |

This was tested with real commits: failing ones on a branch and on `main` were
not promoted, and passing ones were. The first live version was deployed by hand
with the Vercel CLI; every version since has come from a push to `main`. The
[results with run links](docs/DEPLOYMENT.md#test-results), secrets, migration
rules and preview limits are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Local setup

You need Python 3.12 with [uv](https://docs.astral.sh/uv/) and Node 20.19 or newer
(pinned in `frontend/.nvmrc`).

### Backend

```bash
cd backend
uv sync
cp .env.example .env

# Generate a strong JWT secret and paste it into .env as JWT_SECRET
openssl rand -hex 32

uv run alembic upgrade head
uv run python -m scripts.seed_demo   # seeds test accounts + sample events (idempotent)

uv run pytest                        # runs the 241 backend tests
uv run uvicorn app.main:create_app --factory --reload   # API on http://localhost:8000
```

The seed (`backend/scripts/seed_demo.py`) is idempotent: re-running it skips the
accounts and event codes that already exist instead of creating duplicates, so
it is safe to run any time.

Environment variables (see `.env.example`):

| Variable | Example | Purpose |
| -------- | ------- | ------- |
| `DATABASE_URL` | `sqlite:///./event_booking.db` | SQLite file locally, or a PostgreSQL URL (`postgres://...` from Neon works as is) |
| `DATABASE_POOL` | `persistent` | PostgreSQL only: `serverless` in production, where Neon does the pooling |
| `JWT_SECRET` | (generated hex) | Signs and verifies JWTs, at least 32 characters |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime; the frontend logs out automatically when it ends |
| `CORS_ORIGINS` | `["http://localhost:5173"]` | Frontend origins allowed to call the API |
| `BCRYPT_ROUNDS` | `12` | Password hashing cost |
| `ADMIN_NAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` | | Only for `scripts.seed_admin`, which creates your own admin |

#### Test accounts

After running `uv run python -m scripts.seed_demo`, two accounts are available
for local review (the live demo has the same ones):

| Role | Email | Password |
| ---- | ----- | -------- |
| Admin | `admin@encore.test` | `Admin123!` |
| User | `user@encore.test` | `User123!` |

> These are **seed data for review only**, not real credentials. The passwords
> are hashed with bcrypt (the same `AuthService` that registration uses) before
> being stored. Never reuse them anywhere real.

The admin account can create, edit, add seats to and delete events straight
away; the user account is a normal browse-book-and-cancel login. The seed also
loads 6 upcoming sample events across Concert / Conference / Sports / Theatre,
dated a few days to a month ahead, including a free event and one with only 4
seats so the "low seats" state is visible right away.

#### Using the admin side

Log in as `admin@encore.test`. An **Admin** link appears in the navigation (on
phones, open the menu first) and opens `/admin/events`, where you can:

- **New event**: code, name, venue, category, start time, price and seats.
- **Edit**: change any field; the code must stay unique.
- **Add seats**: restock an event, for example a sold out one.
- **Delete**: archive an event after a confirmation. Events with confirmed
  bookings cannot be deleted, and the reason is shown.

Logged in as `user@encore.test`, the Admin link is hidden and opening
`/admin/events` directly shows a 403 page.

#### Promoting a user to admin (local testing)

`POST /api/auth/register` only ever creates `user` accounts: there is
intentionally **no UI or API to become an admin**, as that would be a security
hole. Besides the seeded admin, you can create your own admin with
`scripts.seed_admin` (set `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env` first):

```bash
uv run python -m scripts.seed_admin
```

Or register a normal user in the app and flip the role in the database:

```bash
# from the backend/ directory
sqlite3 event_booking.db "UPDATE users SET role='admin' WHERE email='you@example.com';"
```

The backend reads the role from the database on every request, but the app
caches your user, so **reload the page or log in again** to see the Admin link.

### Frontend

```bash
cd frontend
nvm use
cp .env.example .env   # VITE_API_URL=http://localhost:8000
npm install
npm run dev            # Vite dev server on http://localhost:5173
npm test               # runs the 108 frontend tests
npm run build          # production build into dist/
```

## Screenshots

![The login screen with the gradient hero panel.](docs/screenshots/login.jpg)

![The events dashboard signed in as the seeded admin, with the Admin link in the navigation.](docs/screenshots/dashboard.jpg)

![Search and filters kept in the URL: concerts up to $50.](docs/screenshots/search-filters.jpg)

![The booking dialog with the ticket stepper and the total before confirming.](docs/screenshots/booking-dialog.jpg)

![My bookings with Upcoming, Past and Cancelled tabs.](docs/screenshots/my-bookings.jpg)

![The empty state on My bookings, with a link back to the events.](docs/screenshots/bookings-empty.jpg)

![The admin panel: every event with edit, add seats and delete.](docs/screenshots/admin-events.jpg)

![The admin edit form prefilled for an event.](docs/screenshots/admin-edit-event.jpg)

![The dashboard on a phone in dark mode.](docs/screenshots/dashboard-mobile-dark.jpg)

![My bookings on a phone.](docs/screenshots/my-bookings-mobile.jpg)

## Test report

The full report, including which test file proves which rule, is in
[docs/test-report.md](docs/test-report.md).

Backend test suite (`cd backend && uv run pytest --cov=app --cov=scripts`):

```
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

241 passed, 1 warning in 9.41s
```

The same suite on PostgreSQL (`TEST_DATABASE_URL=postgresql://... uv run pytest`):
239 passed, 2 skipped (the two skipped tests check SQLite-only settings).

Frontend test suite (`cd frontend && npm run test:coverage`):

```
 Test Files  20 passed (20)
      Tests  108 passed (108)

Statements   : 96.95% ( 701/723 )
Branches     : 93.46% ( 372/398 )
Functions    : 95.84% ( 277/289 )
Lines        : 97.25% ( 673/692 )
```

## My AI Usage

**Tools used**

- **Claude Code with Claude Opus 5.5** (terminal and the Claude desktop app):
  used for code generation and implementation across every phase (backend
  services, tests, frontend components, seed scripts, CI, deployment), following
  the rules I wrote in `CLAUDE.md`.
- **A separate planning conversation with Claude (Anthropic)**: used to turn the
  assessment PDF into `REQUIREMENTS.md`, choose the stack and write the
  phase-by-phase `PLAN.md` before any code was written.

**Concrete examples** (see `PROMPTS.md` for the full chronological log)

1. **TDD for the booking rules.** For each slice I had Claude Code write the
   failing tests first and show the failures, committed them as `(red)`, and
   only then let it write the code as `(green)`. For seats this meant a test
   that reads an event, lets a competing booking take the seats, and proves the
   stale booking is rejected and seats never go negative, plus a test that forces
   a failure after the seat decrement and proves nothing changed.

2. **Red tests that failed for the wrong reason.** In the first frontend slice
   some "red" tests errored because the routes did not exist yet, instead of
   failing on an assertion. The rule in `CLAUDE.md` (red must fail for the
   expected reason) caught it, and the stubs were reshaped before committing.

3. **Checking in a real browser.** Tests passed, but looking at the app at 375,
   768 and 1280 pixels showed the Search button in the wrong colour and the
   mobile filter panel ignoring Escape. A final review also found the dialog
   focus trap and keyboard tabs had no tests even though accessibility relied on
   them. All were fixed and tested before ticking the requirement.

4. **A deployment decision (Fly.io to Vercel only).** I could not use Fly.io,
   so I decided to deploy everything on Vercel. That meant production could not
   keep a SQLite file, so the backend was made to run on PostgreSQL too, built
   test-first, and the whole suite now runs on a real Postgres in CI. I logged in
   to Vercel and accepted Neon's terms myself; Claude Code created the projects,
   set the secrets, migrated and seeded the database and checked the live API.

**Reflection**

I used Claude Code throughout this project to move faster while keeping
responsibility for the result myself. It wrote scaffolding, tests, services and
components, but the rules came first: I wrote `CLAUDE.md`, `PLAN.md` and
`REQUIREMENTS.md` before any code, and every task had to follow them.

The biggest lesson was that AI-generated code should be reviewed like a pull
request from another developer. It was confident about code that a linter, a
failing test or a quick look in the browser proved wrong, so I kept checking the
logic, the edge cases and the running app instead of trusting the summary.

Keeping red and green as separate commits from the start made the history easy
to follow and made mistakes easy to spot. The first 13 commits were committed by
hand without the `Co-authored-by` trailer; every commit from `e26e0c1` onwards
has it, and I did not rewrite history to add it.

Overall, AI made me much faster at the parts that are mostly typing, but reliable
software still depended on clear rules, tests written first, careful review and
taking ownership of the final decisions, such as owner-only cancellation, the
demo accounts on the live site and moving production to PostgreSQL.
