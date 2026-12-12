# Encore: Event Ticket Booking System

A full stack ticket booking app built test first for the Incubyte TDD kata. Users browse and search upcoming events, book tickets and manage their bookings. Admins create, edit, restock and archive events. The backend guarantees that seats are never oversold, even when two people book the last seat at the same moment.

![Events dashboard](docs/screenshots/dashboard.jpg)

## Contents

1. [Features](#features)
2. [Live demo](#live-demo)
3. [Tech stack and architecture](#tech-stack-and-architecture)
4. [Key design decisions](#key-design-decisions)
5. [Local setup](#local-setup)
6. [API reference](#api-reference)
7. [Running tests and test report](#running-tests-and-test-report)
8. [Screenshots](#screenshots)
9. [Known limits](#known-limits)
10. [My AI Usage](#my-ai-usage)

## Features

**Users**
- Register and log in (JWT). The session survives a page reload, expires on time, and logging out in one tab logs out every tab.
- Browse upcoming events as ticket-styled cards with category, start time, price and a seats meter.
- Search by name and filter by venue, category, date range and price range. Filters live in the URL, so results can be refreshed, shared and navigated with back and forward.
- Book 1 or more tickets in a dialog that shows the total before confirming. Sold out and already started events cannot be booked.
- My Bookings with Upcoming, Past and Cancelled tabs, and cancellation with a confirm step.

**Admins**
- Manage events in a table (cards on phones): create, edit, add seats and delete with confirmation.
- Deleting an event that has confirmed bookings is blocked. Otherwise the event is archived, so booking history is kept.

**Everywhere**
- Responsive from 375px phones to desktop, with a mobile menu and a slide-over filter panel.
- Dark mode that follows the system setting until you choose, with no flash on load.
- Loading skeletons, empty states, error states with retry, and toasts.
- Keyboard friendly: focus trapped in dialogs, Escape to close, arrow keys on tabs, a skip link, visible focus rings, labelled fields, WCAG AA colour contrast.

## Live demo

| | URL |
|---|---|
| Frontend (Vercel) | https://encore-olive-omega.vercel.app |
| Backend API (Vercel serverless function) | https://encore-api-xi.vercel.app |
| API docs (Swagger UI) | https://encore-api-xi.vercel.app/docs |
| Database | PostgreSQL on Neon, connected through the Vercel Marketplace |

The live demo is seeded with the same [test accounts](#test-accounts) and six sample events, so reviewers can log in straight away: `admin@encore.test` / `Admin123!` for the admin side, `user@encore.test` / `User123!` as a normal user. They are demo data only. Anyone who reads this README can use the admin account on the live demo, so treat its data as public and disposable.

How to deploy: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Tech stack and architecture

| Layer | Tools |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0 (typed ORM), Alembic, SQLite file locally and PostgreSQL in production (psycopg 3), Pydantic v2, pydantic-settings, PyJWT, bcrypt |
| Backend tests and tooling | pytest, pytest-cov, FastAPI TestClient, uv, ruff, mypy |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS v4, React Router v7, TanStack Query v5 |
| Frontend tests and tooling | Vitest, React Testing Library, MSW, oxlint |
| Delivery | GitHub Actions CI, Vercel (backend as a Python serverless function, frontend as a static site), Neon PostgreSQL, Docker image for any container host |

### Backend layers

```mermaid
flowchart LR
    Client["React app"] -->|HTTP + JWT| Router["Routers<br/>auth, events, bookings"]
    Router -->|"one call each"| Service["Services<br/>all business rules"]
    Service -->|Protocol| RepoP["Repository protocols"]
    Service -->|Protocol| Clock["Clock"]
    RepoP -.implemented by.-> Repo["SQLAlchemy repositories"]
    Repo --> DB[("SQLite file locally<br/>PostgreSQL in production")]
    Service -->|raises| Errors["Domain errors"]
    Errors --> Handlers["error_handlers.py<br/>one place maps errors to HTTP"]
```

- **Routers are thin.** They validate input with Pydantic, call one service method and return a response schema.
- **Services hold every rule** and depend only on repository `Protocol`s and a `Clock`, wired in `api/deps.py` (Dependency Inversion). Unit tests swap in in-memory fakes and a fixed clock.
- **Domain errors** are plain Python exceptions. `api/error_handlers.py` is the only place that turns them into status codes.

```
backend/
  app/
    main.py            create_app(), routers, exception handlers, CORS
    core/              config, password hashing, JWT, clock, transactions
    db/                base, session (SQLite pragmas or Postgres pool), models
    domain/            errors and enums
    auth/ events/ bookings/ users/
                       router.py, service.py, schemas.py, repository.py per feature
    api/               dependency wiring, error handlers, health check
  alembic/             migrations
  scripts/             seed_admin.py, seed_demo.py, start.sh
  tests/unit/          services with fakes
  tests/integration/   HTTP tests against a temporary SQLite file, or a fresh Postgres database
frontend/
  src/api/             typed API client, error type
  src/app/             routes, providers, query client, status pages
  src/components/      layout, theme toggle, UI kit (Button, Dialog, fields, toasts)
  src/features/        auth, events, bookings, admin (pages, hooks, rules, tests)
  src/test/            MSW server, fixtures, render helpers
```

## Key design decisions

- **Money in integer cents.** Prices are stored and sent as `ticket_price_cents`, `unit_price_cents` and `total_price_cents`, never floats. The frontend formats them as US dollars and converts typed dollar amounts back to cents.
- **Price snapshot.** A booking stores the unit and total price at booking time, so a later price change never alters existing bookings.
- **Atomic seats.** Booking runs `UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n`, checks that exactly one row changed, then inserts the booking in the same transaction. A stale read cannot oversell: a test reads the event, lets a competing booking take the seats, and proves the second booking is rejected and seats never go negative.
- **Rollback.** If anything fails after the seat decrement, the whole transaction rolls back. A test forces a failure after the decrement and checks that seats and bookings are unchanged.
- **Atomic cancellation.** `UPDATE bookings SET status = 'cancelled' ... WHERE id = :id AND status = 'confirmed'`. Seats are returned only when that update changed one row, so cancelling twice returns the seats once.
- **Owner-only cancellation.** Only the person who made a booking can cancel it; admins cannot cancel other people's bookings. This was my decision during Phase 5. A consequence is that an event with confirmed bookings cannot be deleted until its bookers cancel.
- **Soft delete.** `DELETE /api/events/{id}` returns 409 when the event has confirmed bookings. Otherwise it sets `deleted_at`. Archived events disappear from lists, search and get-by-id, but their booking history stays intact.
- **Database integrity.** CHECK constraints (`seats_available >= 0`, `ticket_price_cents >= 0`, `tickets >= 1`, `total_price_cents >= 0`), foreign keys (`PRAGMA foreign_keys=ON` on every connection), unique `events.code` and `users.email`, and indexes on `bookings.user_id` and `bookings.event_id`. Integration tests insert bad rows directly and prove the database rejects them.
- **Injected clock.** Services never call `datetime.now()`. "Has this event started?" is decided by an injected `Clock`, so time rules are deterministic in tests. All times are stored and returned in UTC; the frontend shows them in the user's local time.
- **Search semantics.** `name` and `venue` are case-insensitive partial matches. `date_from` and `date_to` are inclusive UTC dates, and `date_to` covers the whole day. `min_price` and `max_price` are inclusive cents. Empty values mean no filter. `date_from > date_to` or `min_price > max_price` returns 422. `/api/events/search` is declared before `/api/events/{id}`, and a test proves "search" is never read as an id.
- **SQLite locally, PostgreSQL in production.** Locally and in most tests the app uses a SQLite file: no extra infrastructure, with foreign keys switched on and `busy_timeout` for concurrent writers. Vercel functions cannot keep a file between requests, so the live app uses PostgreSQL on Neon. All SQL goes through SQLAlchemy, so the same code runs on both; `DATABASE_URL` decides which. Hosted `postgres://` URLs are converted to the psycopg driver automatically. Setting `TEST_DATABASE_URL` runs the whole test suite against Postgres, one fresh database per test, and CI does this on every push.
- **Admins are never created through the API.** Registration always creates role `user`. Admins come from `scripts/seed_admin.py` (production, using environment variables) or `scripts/seed_demo.py` (local test accounts). Both are idempotent.

## Local setup

Requirements: Python 3.12 with [uv](https://docs.astral.sh/uv/), Node 20.19 or newer (pinned in `frontend/.nvmrc`).

### Backend

```bash
cd backend
uv sync
cp .env.example .env
```

Edit `.env` and set `JWT_SECRET` to a random string of at least 32 characters, then:

```bash
uv run alembic upgrade head
uv run python -m scripts.seed_demo
uv run uvicorn app.main:create_app --factory --reload
```

`scripts.seed_demo` creates the [test accounts](#test-accounts) and six sample events. To create only your own admin from `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env` instead (this is what production runs), use `uv run python -m scripts.seed_admin`.

The API runs on http://localhost:8000, with interactive docs at http://localhost:8000/docs.

### Frontend

```bash
cd frontend
nvm use
cp .env.example .env
npm install
npm run dev
```

The app runs on http://localhost:5173.

### Test accounts

After running `uv run python -m scripts.seed_demo`, two accounts are available for local review:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@encore.test` | `Admin123!` |
| User | `user@encore.test` | `User123!` |

These are seed data for local review only, not real credentials. The passwords are hashed with bcrypt (the same `AuthService` and `BcryptPasswordHasher` used by registration) before being stored. Never reuse them anywhere real.

The seed also adds six upcoming events (codes starting with `DEMO-`) across all four categories, dated a few days to a month from the moment you run it. Running it again is safe: existing accounts and event codes are skipped. It is never run in production; the Docker start script only runs `scripts.seed_admin` with secrets from the host.

### Using the admin side

1. Open http://localhost:5173 and log in as `admin@encore.test`.
2. An **Admin** link appears in the top navigation (on phones, open the menu first). It goes to `/admin/events`.
3. From **Manage events** you can:
   - **New event**: create an event with code, name, venue, category, start time, price and seats.
   - **Edit**: change any field. The code must stay unique.
   - **Add seats**: restock an event, for example a sold out one.
   - **Delete**: archive an event after a confirmation. Events with confirmed bookings cannot be deleted, and the reason is shown.

Admins can also browse and book like any user. Logged in as `user@encore.test`, the Admin link is hidden, and opening `/admin/events` directly shows a 403 page. The backend checks the role on every admin endpoint, so hiding the link is only for convenience.

There is no way to become an admin through the app: registration always creates a normal user. Admins come only from `scripts.seed_demo` (locally) or `scripts.seed_admin` (with your own email and password from the environment).

### Environment variables

Backend (`backend/.env`, read by pydantic-settings):

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `DATABASE_URL` | no | `sqlite:///./event_booking.db` | A SQLite file locally, or a PostgreSQL URL (`postgres://...` from Neon works as is) |
| `JWT_SECRET` | yes | none | Key that signs tokens, at least 32 random characters |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | no | `60` | Token lifetime; the frontend logs out automatically when it ends |
| `CORS_ORIGINS` | no | `["http://localhost:5173"]` | JSON list of allowed frontend origins |
| `BCRYPT_ROUNDS` | no | `12` | Password hashing cost |
| `ADMIN_NAME` | no | `Administrator` | Name of the seeded admin |
| `ADMIN_EMAIL` | for seeding | none | Email of the seeded admin |
| `ADMIN_PASSWORD` | for seeding | none | Password of the seeded admin |

Frontend (`frontend/.env`):

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | Backend base URL |

`.env` files are gitignored. Only `.env.example` files are committed.

### Security note

For this assignment the JWT is stored in `localStorage` so the session survives a reload. In production I would use an HttpOnly, Secure, SameSite cookie, so scripts on the page cannot read the token. Roles are always enforced by the backend; the UI only hides admin features.

### Useful commands

```bash
# backend
uv run pytest
uv run pytest --cov=app --cov-report=term-missing --cov-report=html
uv run ruff check . && uv run ruff format --check . && uv run mypy app

# frontend
npm test
npm run test:coverage
npm run lint && npm run build
```

## API reference

Every endpoint is under `/api`. Every events and bookings endpoint needs `Authorization: Bearer <token>`. Full schemas are in Swagger UI at `/docs`.

| Method and path | Auth | Success | Purpose |
|---|---|---|---|
| `POST /api/auth/register` | none | 201 | Create a user account (role is always `user`) |
| `POST /api/auth/login` | none | 200 | Get an access token and the user |
| `GET /api/auth/me` | user | 200 | Current user, used to restore the session on reload |
| `GET /api/events` | user | 200 | Upcoming events, soonest first |
| `GET /api/events/search` | user | 200 | Search with `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` (cents) |
| `GET /api/events/{id}` | user | 200 | One event, used by the admin edit form |
| `POST /api/events` | admin | 201 | Create an event |
| `PUT /api/events/{id}` | admin | 200 | Update an event |
| `DELETE /api/events/{id}` | admin | 204 | Archive an event with no confirmed bookings |
| `POST /api/events/{id}/add-seats` | admin | 200 | Add seats, body `{ "seats": n }` |
| `POST /api/events/{id}/book` | user | 201 | Book tickets, body `{ "tickets": n }` |
| `GET /api/bookings/me` | user | 200 | My bookings with event details |
| `POST /api/bookings/{id}/cancel` | owner | 200 | Cancel my booking and return the seats |
| `GET /api/health` | none | 200 | Health check for the host |

### Errors

Every error has the same body:

```json
{ "error": "INSUFFICIENT_SEATS", "message": "Not enough seats are available for this booking." }
```

| Status | Error code | When |
|---|---|---|
| 400 | `EVENT_ALREADY_STARTED` | Booking or cancelling after the event has started |
| 401 | `INVALID_CREDENTIALS` | Wrong email or password |
| 401 | `INVALID_TOKEN` | Missing, malformed or expired token (also sends `WWW-Authenticate: Bearer`) |
| 403 | `ADMIN_REQUIRED` | A normal user calls an admin endpoint |
| 403 | `NOT_BOOKING_OWNER` | Cancelling someone else's booking |
| 404 | `EVENT_NOT_FOUND` | Unknown or archived event |
| 404 | `BOOKING_NOT_FOUND` | Unknown booking |
| 404 | `NOT_FOUND` | Unknown URL |
| 405 | `METHOD_NOT_ALLOWED` | Wrong HTTP method for a URL |
| 409 | `EMAIL_ALREADY_REGISTERED` | Registering an email that exists (any case) |
| 409 | `DUPLICATE_EVENT_CODE` | Creating or renaming an event to a code that exists |
| 409 | `INSUFFICIENT_SEATS` | Booking more tickets than seats left |
| 409 | `BOOKING_ALREADY_CANCELLED` | Cancelling a booking twice |
| 409 | `EVENT_HAS_BOOKINGS` | Deleting an event that has confirmed bookings |
| 422 | `VALIDATION_ERROR` | Any schema failure: missing fields, bad email, short password, negative price, bad dates, `date_from > date_to`, `min_price > max_price` |
| 422 | `INVALID_TICKET_COUNT` | Booking fewer than 1 ticket |
| 422 | `INVALID_SEAT_COUNT` | Adding fewer than 1 seat |
| 500 | `INTERNAL_ERROR` | Unexpected failure; no internal details are leaked |

## Running tests and test report

Full report with coverage tables and a map of which test proves what: [docs/test-report.md](docs/test-report.md).

| Suite | Tests | Coverage |
|---|---|---|
| Backend unit | 85 passed | |
| Backend integration | 148 passed | |
| **Backend total** | **233 passed** | **99%** |
| **Frontend** | **108 passed** | **96.95% statements, 93.46% branches** |

```
backend$ uv run pytest --cov=app --cov=scripts
233 passed, 1 warning in 9.25s
TOTAL                          894      5     88      1    99%

frontend$ npm run test:coverage
Test Files  20 passed (20)
     Tests  108 passed (108)
Statements   : 96.95% ( 701/723 )
Branches     : 93.46% ( 372/398 )
```

CI (`.github/workflows/ci.yml`) runs on every push and pull request: ruff, ruff format, mypy, a migration drift check and pytest with a 90% coverage gate for the backend; the same migrations and tests again on PostgreSQL 16; oxlint, Vitest with coverage and the production build for the frontend; and a Docker job that builds the backend image and checks `/api/health`.

### TDD in the history

The backend was built in slices, each with a failing test commit followed by the commit that makes it pass. `git log --oneline` shows the pairs, for example:

```
8a87ea2 test: past events, atomic seats and rollback (red)
9681fbf feat: past events, atomic seats and rollback (green)
2b745d0 test: cancel bookings and block deleting booked events (red)
d4bca84 feat: cancel bookings and block deleting booked events (green)
```

The frontend followed the same pattern per slice (F2 to F5).

## Screenshots

| | |
|---|---|
| ![Login](docs/screenshots/login.jpg) Login | ![Search and filters](docs/screenshots/search-filters.jpg) Search and filters in the URL |
| ![Booking dialog](docs/screenshots/booking-dialog.jpg) Booking dialog | ![My bookings](docs/screenshots/my-bookings.jpg) My bookings |
| ![Admin events](docs/screenshots/admin-events.jpg) Admin: manage events | ![Admin edit](docs/screenshots/admin-edit-event.jpg) Admin: edit event |
| ![Mobile dark mode](docs/screenshots/dashboard-mobile-dark.jpg) Phone, dark mode | ![Mobile bookings](docs/screenshots/my-bookings-mobile.jpg) Phone, my bookings |

## Known limits

- The seats meter uses a fixed scale, because events store seats left but not the original capacity.
- The admin table lists upcoming events only, the same as the public list.
- Because cancellation is owner only, an event with confirmed bookings cannot be deleted by an admin until those bookings are cancelled.
- Prices are shown in US dollars; there is no multi-currency support.
- The live backend runs as Vercel serverless functions, so the first request after a quiet period is slower while a function starts.
- Deploys to Vercel are run from the CLI (see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)); they are not triggered by GitHub pushes yet.

## My AI Usage

### Tools

- **Claude (chat)** for planning before writing code: turning the assessment PDF into `REQUIREMENTS.md`, choosing the stack, and drafting the phased plan in `PLAN.md`.
- **Claude Code** in the terminal and the desktop app for implementation, guided by the rules I wrote in `CLAUDE.md`.

### How I used them

- I wrote the process rules in `CLAUDE.md` before any code: strict red then green commits per slice, no business logic in routers or components, money in cents, conditional updates for seats and cancellation, the HTTP status table, and the error body shape. Claude Code had to follow them on every task.
- For each slice I asked Claude Code to write the failing tests first and show the failures, then I committed the red step myself before it wrote the production code. From Phase 7 onwards I let it run the commits and pushes itself, with short messages that say what the AI did and what I decided.
- I made the product decisions when they came up, for example that only the booking owner can cancel (not admins), and I reviewed the concurrency and rollback tests by hand.
- I tested the running app myself in the browser preview, including registering, booking and checking My Bookings, and asked for fixes where it looked wrong.
- Every commit from `e26e0c1` onwards has a `Co-authored-by: Claude` trailer. The first 13 commits (initial setup to `5befbe6`) were committed by hand without it, and I did not rewrite history to add it. The raw chat history is in `prompts/`, and `PROMPTS.md` lists the prompts phase by phase.

### Where the AI was wrong and how it was caught

- **Red tests failing for the wrong reason.** In the first frontend slice some "red" tests errored because the routes did not exist yet instead of failing on an assertion. The rule in `CLAUDE.md` (red must fail for the expected reason) caught it, and the stubs were reshaped so the tests failed on assertions.
- **React rule violations.** The first session code read refs during render; the strict linter rejected it and the session was rewritten as a small external store.
- **Duplicate text.** A sold-out card said "Sold out" twice, which a test that looked for one "Sold out" exposed.
- **Case-insensitive file names.** `eventForm.ts` and `EventForm.tsx` clashed on macOS; the rules file was renamed.
- **Flaky timing test.** A token-expiry test used a 1-second token and failed now and then because `exp` is rounded to whole seconds. Running the suite repeatedly exposed it, and the test now uses 2 seconds.
- **Things only a real browser showed.** Checking the app at 375, 768 and 1280 pixels showed the Search button rendering in the wrong colour and the mobile filter panel ignoring Escape. Both were fixed and the Escape case got a test.
- **Coverage gaps.** The final review found the dialog focus trap and keyboard tabs had no tests even though accessibility relied on them; tests were added before ticking the requirement.

### Reflection

The AI made me much faster at the parts that are mostly typing: test fixtures, schemas, Tailwind layouts and repetitive CRUD. The rules in `CLAUDE.md` mattered more than any single prompt, because they kept the work small, test first and reviewable. The AI still needed checking: it was confident about code that a linter, a test or a quick look in the browser proved wrong. Keeping red and green as separate commits made those mistakes easy to spot and the history easy to follow.
