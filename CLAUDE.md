# CLAUDE.md

Instructions for Claude Code in this repository. Read this fully before every task.

## Project

Event Ticket Booking System, built as the Incubyte TDD kata. Monorepo:

- `backend/`: Python 3.12, FastAPI, SQLAlchemy 2.0 (typed ORM), Alembic migrations, SQLite (file based) locally and PostgreSQL (Neon) in production, Pydantic v2, pydantic-settings, PyJWT, bcrypt. Tests: pytest, pytest-cov, FastAPI TestClient (httpx). Tooling: uv, ruff (lint + format), mypy.
- `frontend/`: React + TypeScript (Vite), Tailwind CSS, React Router, TanStack Query. Tests: Vitest, React Testing Library, MSW.
- `.github/workflows/ci.yml`: lint, type check, test with coverage, build, on every push to `main` and every PR. On `main` it then migrates the Neon database, and Vercel promotes the new version only when the `Ready for production` job passes. Never deploy from the CLI, and keep migrations backward compatible (see `docs/DEPLOYMENT.md`).
- `prompts/`: raw AI chat history for the assessment. Never touch it.

The phased plan lives in `PLAN.md`. Every requirement from the assessment PDF is listed in `REQUIREMENTS.md`. Work on one phase at a time and do not start the next phase unless asked. At the end of each phase, tick the items in `REQUIREMENTS.md` that the phase completed and point to the test or file that proves each one. Never tick an item on intent or partial work: if no test or file proves it yet, it stays unticked.

## Non-negotiable process rules (the assessment is graded on these)

### 0. I commit and push myself. You never do.

- **Never run `git add`, `git commit`, `git push`, `git reset`, `git rebase`, `git stash` or any command that changes git history.** Read-only git commands (`git status`, `git diff`, `git log`) are fine.
- At every commit point below, stop and show a **COMMIT CHECKPOINT**, then wait. Do not write any more code until I reply "committed".
- At the end of every phase, show a **PUSH CHECKPOINT** after the last commit checkpoint, then wait until I reply "pushed".

COMMIT CHECKPOINT format (use it exactly):

```
==================== COMMIT CHECKPOINT (red | green | refactor | chore) ====================
Behaviour: <what this commit covers>
Tests: <command run> -> <result, e.g. 1 failed as expected / 42 passed>
Files changed:
  <list from git status>

Commit message (also saved to .commit-msg.txt):
<the full message, see format below>

Run:
  git add -A
  git commit -F .commit-msg.txt

Reply "committed" and I will continue.
=============================================================================================
```

Before showing it, write the full commit message to `.commit-msg.txt` in the repo root (this file is gitignored), overwriting the previous one, so I can commit with `-F` on any shell.

PUSH CHECKPOINT format:

```
==================== PUSH CHECKPOINT: end of Phase <N> ====================
Summary of this phase: <3 to 5 bullets>
REQUIREMENTS.md items ticked: <list>
Full suite: <backend and frontend results, coverage %>
Before pushing: copy today's Claude Code transcripts into prompts/ (see PLAN.md) and commit them:
  git add prompts && git commit -m "docs: add AI chat history for phase <N>"
Then run:
  git push
Reply "pushed" before we start the next phase.
===========================================================================
```

### 1. Strict TDD with visible Red-Green-Refactor commits

Work in **slices**. Each phase in `PLAN.md` lists its slices; a slice is a small group of related behaviours. **Commit budget: about 10 commits per phase, never more than 12.** Follow the slice table and the commit count given for each phase.

For every slice:

1. **RED**: write all the failing tests for the slice's behaviours. Run them. Confirm each fails for the expected reason (an assertion failure, not an import error or typo). Show the failing output, then one COMMIT CHECKPOINT with message
   `test: <slice summary> (red)`
2. **GREEN** (only after I reply "committed"): write the minimum production code to make them all pass. Run the full suite. Show one COMMIT CHECKPOINT with message
   `feat: <slice summary> (green)` or `fix: ...`
3. **REFACTOR**: only when clearly worth it, and it counts toward the budget. Tests stay green. COMMIT CHECKPOINT with `refactor: <what changed>`.

Never write production code before I have committed its failing tests. Never merge two slices into one checkpoint, and never split a slice into more checkpoints than the plan says. Keep red and green separate even if I ask you to go faster.

List every behaviour covered by the slice in the commit body, so the history still reads behaviour by behaviour.

Scaffolding, config, tooling and docs work (no behaviour) gets the number of checkpoints stated in the phase, with `chore:`, `build:`, `ci:` or `docs:` and no red step.

### 2. Commit message format (mandatory AI co-authorship)

Every commit message you write uses Conventional Commits, a short honest body, then two blank lines, then the co-author trailer:

```
feat: reject booking when tickets exceed seats available (green)

Used Claude Code to implement the seat check in BookingService after
the failing test was written. Reviewed the conditional UPDATE manually.


Co-authored-by: Claude <noreply@anthropic.com>
```

The body must state what the AI actually did in that commit. Never omit the trailer.

### 3. Never do these

- Never copy code from other repositories or published kata solutions.
- Never commit secrets. Settings come from environment variables via pydantic-settings; keep `.env.example` current and `.env` gitignored.
- Never edit, summarise, move or delete anything in `prompts/`.
- Never use an in-memory database for the running app. Locally the app uses a SQLite file; the deployed app uses PostgreSQL on Neon (Vercel functions cannot keep a file). Unit tests may use in-memory fakes of repositories; integration tests use a temporary SQLite file per test, or a fresh PostgreSQL database per test when `TEST_DATABASE_URL` is set. Keep every query portable across both.
- Never use em dashes in documentation or README text.

## Backend architecture (SOLID)

```
router (HTTP)  ->  service (business rules)  ->  repository Protocol  ->  SQLAlchemy repository
```

Folder layout:

```
backend/
  app/
    main.py                 # app factory: create_app(), registers routers + exception handlers
    core/                   # config.py (Settings), security.py (hashing, JWT), clock.py
    db/                     # base.py, session.py, models.py
    domain/                 # errors.py (domain exceptions), enums (Role, Category, BookingStatus)
    auth/                   # router.py, service.py, schemas.py, dependencies.py
    users/                  # repository.py (Protocol + SQLAlchemy impl)
    events/                 # router.py, service.py, schemas.py, repository.py
    bookings/               # router.py, service.py, schemas.py, repository.py
    api/                    # deps.py (DI wiring), error_handlers.py
  alembic/
  scripts/seed_admin.py
  tests/
    unit/                   # services with in-memory fake repositories + fake clock
    integration/            # API tests via TestClient against a temp SQLite file
    conftest.py
```

Rules:

- **Routers are thin**: validate input via Pydantic schemas, call one service method, return a response schema. No business logic, no direct DB queries.
- **Services hold every business rule.** They depend on repository `Protocol`s and a `Clock` protocol, injected through FastAPI `Depends` wiring in `api/deps.py` (Dependency Inversion). Services never import FastAPI, HTTPException or SQLAlchemy session details.
- **Domain errors** live in `app/domain/errors.py` (`DuplicateEventCodeError`, `InvalidTicketCountError`, `InsufficientSeatsError`, `EventAlreadyStartedError`, `EventNotFoundError`, `BookingNotFoundError`, `NotBookingOwnerError`, `BookingAlreadyCancelledError`, `EmailAlreadyRegisteredError`, `InvalidCredentialsError`). One place, `api/error_handlers.py`, maps them to HTTP responses.
- **Clock**: services get "now" from the injected `Clock`, never `datetime.now()` directly, so time rules are deterministic in tests. All datetimes are UTC.
- **Money**: store ticket price and total price as integer cents. Never floats. Schemas expose a decimal string or cents consistently (document the choice in README).
- **Price snapshot**: a booking stores `unit_price_cents` and `total_price_cents` at booking time, so later event price edits never change existing bookings.
- **Atomic seats**: decrement with a conditional update (`UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n`), check `rowcount`, and create the booking in the same transaction. If anything fails after the decrement, the whole transaction rolls back, so seats and bookings are both unchanged.
- **Atomic cancellation**: flip the status with a conditional update (`UPDATE bookings SET status = 'cancelled', cancelled_at = :now WHERE id = :id AND status = 'confirmed'`), check `rowcount`, and return the seats only when exactly 1 row changed, all in one transaction. Cancelling the same booking twice returns the seats once.
- **Event deletion**: `DELETE /api/events/{id}` returns 409 when the event has confirmed bookings. Otherwise it soft-deletes by setting `deleted_at`, so booking history is kept. Archived events are hidden from list, search and get-by-id (404).
- **Search semantics**: `name` and `venue` are case-insensitive partial matches. `date_from` and `date_to` are inclusive dates (UTC); `date_to` covers the whole day. `min_price` and `max_price` are inclusive. Empty parameters mean "no filter". `date_from > date_to` or `min_price > max_price` is a validation error.
- **SQLite specifics** (only on SQLite connections): enable `PRAGMA foreign_keys=ON` on every connection (SQLite ignores FKs otherwise). Add a unique constraint on `events.code` and on `users.email`, and also check in the service for a clean error. Set a `busy_timeout` on every connection so concurrent writers wait instead of failing at once.
- **Database integrity**: the database enforces the rules too, not only the service. CHECK constraints: `seats_available >= 0`, `ticket_price_cents >= 0`, `tickets >= 1`, `total_price_cents >= 0`. Indexes on `bookings.user_id` and `bookings.event_id`. Integration tests prove the constraints and foreign keys are enforced.
- **Auth**: passwords hashed with bcrypt. JWT (HS256) with `sub` = user id and `role`. Registration always creates role `user`; admins come only from `scripts/seed_admin.py` using env vars, or locally from `scripts/seed_demo.py` (test accounts documented in README). Dependencies: `get_current_user`, `require_admin`.
- Use type hints everywhere; mypy must pass.
- OpenAPI docs are served by FastAPI at `/docs`; keep endpoint summaries and response models accurate.

### HTTP status conventions

| Case | Status |
|---|---|
| Schema validation failure, invalid ticket count, invalid search range | 422 |
| Missing or invalid token | 401 |
| Not admin, or not the booking owner | 403 |
| Event or booking not found | 404 |
| Duplicate event code, email already registered, booking already cancelled, not enough seats | 409 |
| Event already started (booking or cancelling) | 400 with a clear message |

Error body shape everywhere: `{ "error": "<ERROR_CODE>", "message": "<human readable>" }`, with codes in upper snake case (for example `EMAIL_ALREADY_REGISTERED`). `api/error_handlers.py` registers a handler for FastAPI's `RequestValidationError` so every validation failure returns 422 with `{ "error": "VALIDATION_ERROR", "message": ... }`, never FastAPI's default `detail` list. Every status code and error code is documented in README.

### Backend testing rules

- **Concurrency**: the primary test is deterministic: read the event, let a competing booking take the seats, then book with the stale read and assert the conditional UPDATE rejects it and seats never go negative. At most one threaded test, using separate sessions and the SQLite `busy_timeout`; it must never be flaky.
- **Rollback**: a test forces a failure after the seat decrement and asserts that both seats and bookings are unchanged.
- **Constraints**: tests insert rows that break each CHECK constraint and foreign key directly through SQLAlchemy and assert the database rejects them.

### Backend routing

- One `APIRouter` per feature (`auth`, `events`, `bookings`), each with its own prefix and tag, all mounted under `/api` in `create_app()`.
- Exact paths from the assessment, no renaming: `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/events`, `GET /api/events`, `GET /api/events/search`, `PUT /api/events/{id}`, `DELETE /api/events/{id}`, `POST /api/events/{id}/book`, `POST /api/events/{id}/add-seats`, `GET /api/bookings/me`, `POST /api/bookings/{id}/cancel`.
- Extra endpoints allowed only to support the UI: `GET /api/auth/me` (restore the session on page reload) and `GET /api/events/{id}` (prefill the admin edit form).
- Declare `GET /api/events/search` before any `/api/events/{id}` route so "search" is never parsed as an id. Keep an integration test that proves it.
- Every events and bookings route requires a valid token, including `GET /api/events` and search.

## Frontend routing and session management

### Routes (React Router, data or component routes)

| Path | Access | Page |
|---|---|---|
| `/login` | guests only | Login |
| `/register` | guests only | Register |
| `/` | logged in | Events dashboard (upcoming events, search and filters) |
| `/bookings` | logged in | My Bookings |
| `/admin/events` | admin | Manage events table |
| `/admin/events/new` | admin | Create event form |
| `/admin/events/:id/edit` | admin | Edit event form |
| `*` | anyone | 404 page |

- Route guards as layout components: `RequireAuth` (redirects to `/login` and remembers the page the user wanted), `RequireAdmin` (shows 403 page or redirects home for non-admins), `GuestOnly` (logged-in users visiting `/login` or `/register` go to `/`).
- After login, return the user to the page they originally requested; otherwise go to `/`.
- Search and filter values live in the URL query string (`/?name=jazz&category=concert&minPrice=10`) so results survive refresh, can be shared, and work with browser back and forward.
- Lazy-load the admin pages. Show a route-level loading state and an error boundary per route.
- Active link styling in the navbar; admin links visible only to admins.
- Production deploy must rewrite all unknown paths to `index.html` (for example `vercel.json` rewrites) so refreshing `/bookings` does not 404.

### Session

- On login, store the JWT and user (id, name, email, role) in an `AuthProvider` context, persisted to `localStorage`. README notes that `localStorage` is used for this assignment and that HttpOnly cookies would be the production choice.
- On app start, if a token exists, call `GET /api/auth/me` to validate it and restore the user. Show a splash/loading state until this finishes, so guards never flash the wrong page.
- Read the token's `exp` claim and log the user out automatically when it expires, with a "session expired, please log in again" toast.
- Any 401 from the API logs the user out and redirects to `/login`, keeping the current location to return to.
- Logout clears the token, user, and the TanStack Query cache, then redirects to `/login`.
- Sync across tabs with the `storage` event: logging out in one tab logs out all tabs.
- The token expiry time is configured on the backend via env (for example 60 minutes) and documented in README.
- Never trust the client for roles: the UI hides admin features, but the backend enforces them.

## Frontend rules

- Feature folders: `src/features/{auth,events,bookings,admin}`, shared UI in `src/components/ui`, typed API client in `src/api`.
- One API client with the JWT attached automatically; a 401 response logs the user out.
- Server state through TanStack Query; no ad hoc fetching inside components.
- Small single-purpose components, accessible forms (labels, aria attributes, keyboard support).
- Mobile-first responsive layout with Tailwind. Every list has loading, empty and error states.
- Buttons that send a request (Book, Cancel) are disabled while the request is in flight, so a double click never submits twice. Tests prove it.
- Tests with Vitest + React Testing Library + MSW, written before the component where practical. Test what the user sees, not internals.
- Semantic HTML5 (`header`, `nav`, `main`, `section`, `article`, `form`, `dialog`), Tailwind for styling, small custom CSS3 only where Tailwind cannot express it (for example keyframe animations).
- Follow the design direction in `PLAN.md` Phase 7. The UI is graded on creativity, visual appeal, responsiveness and user experience, so it must look like a finished product, not a default template.

## Code style: no comments, simple clear names

- **Write no comments in code.** No inline comments, no block comments, no docstrings, no commented-out code, no TODOs. This applies to Python, TypeScript, TSX, tests and config. If code needs a comment to be understood, rename or extract until it does not.
- Documentation lives outside the code: README, FastAPI OpenAPI `summary`/`description` on routes, Pydantic `Field(description=...)`, and test names that read as specifications.
- Function and variable names are short, simple and say exactly what they do: `book_tickets`, `cancel_booking`, `find_upcoming`, `add_seats`, `is_sold_out`, `has_started`. Verb first for functions, noun for values, `is_`/`has_`/`can_` for booleans.
- No abbreviations (`evt`, `bk`, `usr`, `cnt`). No vague names (`data`, `info`, `handle`, `process`, `manager`, `helper`, `utils`).
- Functions do one thing and stay short (aim under 20 lines). Prefer early returns over nested `if`.
- No magic numbers or strings: use named constants and enums.
- Test names read as specifications: `test_rejects_booking_when_event_has_already_started`, `it('disables the book button when the event is sold out')`.

## Commands

```bash
# backend
cd backend
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run python -m scripts.seed_admin
uv run python -m scripts.seed_demo
uv run uvicorn app.main:create_app --factory --reload
uv run pytest
uv run pytest --cov=app --cov-report=term-missing --cov-report=html
uv run ruff check . && uv run ruff format --check . && uv run mypy app

# frontend (Node 20.19+, pinned in frontend/.nvmrc)
cd frontend
nvm use
cp .env.example .env
npm install
npm run dev
npm test
npm run test:coverage
npm run lint && npm run build
```

Keep these working and update this section if anything changes.

## Definition of done for any task

- Test written first, red checkpoint committed by me, then green, then refactor if needed
- I have replied "committed" for every checkpoint, and "pushed" at the end of the phase
- Full suite green, ruff and mypy clean, coverage not reduced (target 90%+ on backend)
- No business logic in routers or React components
- No comments anywhere in the code, names are simple and clear
- Matching items ticked in `REQUIREMENTS.md`, each only when a test or file proves it, with that proof written next to the item
- `.env.example`, README and this file updated if setup or behaviour changed
