# PLAN.md: Event Ticket Booking System (Incubyte TDD Kata)

Stack: FastAPI + SQLAlchemy + Alembic + SQLite (backend), React + TypeScript + Vite + Tailwind (frontend), GitHub Actions (CI), Docker for deployment.

How to use this file: run one phase per Claude Code session (or a few). Paste the prompt for that phase, review every change before you commit it, and read the code yourself. You will be asked to explain it in the interview.

## When you commit and when you push

You run every git command yourself. Claude Code never commits or pushes; it stops and tells you.

| When | What you do |
|---|---|
| Claude Code shows a **COMMIT CHECKPOINT** | Review the diff (`git diff`), then run `git add -A` and `git commit -F .commit-msg.txt`, then reply `committed` |
| Claude Code shows a **PUSH CHECKPOINT** (end of every phase) | Copy the day's transcripts into `prompts/`, commit them, run `git push`, reply `pushed` |
| You stop for the day in the middle of a phase | Commit any open checkpoint, copy transcripts into `prompts/`, commit, `git push` |
| After every push from Phase 8 onward | Open GitHub Actions and confirm CI is green before starting the next phase |

Commit budget: **about 10 commits per phase, never more than 12.** Each TDD phase is split into slices (listed in each phase). A slice is a small group of related behaviours and gets exactly two commits: red (all the slice's failing tests) and green (the code that passes them). A refactor commit is added only when it is clearly worth it, and it counts toward the budget.

| Phase | Commits |
|---|---|
| 0 Repo setup | 1 |
| 1 Backend scaffold | 2 |
| 2 Auth | 8 |
| 3 Events CRUD | 9 |
| 4 Search | 6 |
| 5 Bookings | 10 |
| 6 Hardening | 3 |
| 7 Frontend | 10 |
| 8 CI/CD and deploy | 3 |
| 9 README and submission | 3 to 4 |
| prompts/ exports | 1 per push |

Total: roughly 60 to 65 commits, with the red then green pattern clearly visible.

If you forget a checkpoint and Claude Code moves on, ask it to stop, then commit the red test and the green code separately with `git add -p` so the history still shows red then green.

---

## Phase 0: Repository setup (do this by hand, before Claude Code)

1. Create a **brand new** GitHub repo, for example `event-ticket-booking`. The first commit must be dated after you received the assessment.
2. `git init`, add `CLAUDE.md`, `PLAN.md`, `REQUIREMENTS.md`, a `.gitignore` (Python, Node, `.env`, `*.db`, `htmlcov/`, `coverage/`, `.commit-msg.txt`), and an empty `prompts/.gitkeep`.
3. **COMMIT**: `chore: initial repository with project guidelines` (add the co-author trailer, since Claude wrote these files).
4. **PUSH**: connect the GitHub remote and `git push -u origin main`.
5. Install: Python 3.12, `uv`, Node 20+, Claude Code.
6. Claude Code will not commit, so its own attribution setting does not matter. The trailer comes from the message it writes into `.commit-msg.txt`. Check the trailer is there before every commit.
7. **Before you start**, note where Claude Code keeps your transcripts (`~/.claude/projects/<project-folder>/*.jsonl`). Copy them into `prompts/` after every working day. Claude Code cleans up old transcripts after about 30 days by default, so do not leave this to the end.

---

## Phase 1: Backend scaffold (no behaviour yet)

**Prompt:**
> Read CLAUDE.md and PLAN.md. Do Phase 1 only. Scaffold `backend/` with uv: FastAPI, SQLAlchemy 2.0, Alembic, pydantic-settings, PyJWT, bcrypt, pytest, pytest-cov, httpx, ruff, mypy. Create the folder layout from CLAUDE.md with empty modules, an app factory `create_app()`, Settings loaded from env with `.env.example`, a SQLite engine with `PRAGMA foreign_keys=ON`, a `Clock` protocol with `SystemClock` and `FixedClock`, and pytest fixtures that give each integration test a fresh temporary SQLite file and a TestClient with the clock overridable. Add one smoke test for `GET /api/health`. Configure ruff and mypy in pyproject. Give me exactly 2 COMMIT CHECKPOINTS: (1) `build:` project setup, dependencies, ruff and mypy config, folder layout; (2) `chore:` app factory, settings, database, clock, test fixtures and the health smoke test. End with a PUSH CHECKPOINT.

---

## Phase 2: Auth (TDD)

Behaviours (the test checklist):

1. Register creates a user and returns 201 with id, email, name, role `user` (never the password hash)
2. Register rejects a duplicate email with 409
3. Register rejects invalid email / short password with a validation error
4. Password is stored hashed (bcrypt), never plain
5. Login with correct credentials returns a JWT access token
6. Login with wrong password or unknown email returns 401 with the same generic message
7. Protected endpoint without token returns 401; with expired or tampered token returns 401
8. `require_admin` returns 403 for a normal user
9. Registration cannot set role to admin even if `role` is sent in the body
10. `scripts/seed_admin.py` creates an admin from env vars, idempotently
11. `GET /api/auth/me` returns the current user for a valid token and 401 otherwise (used by the frontend to restore the session on reload)
12. Token carries an `exp` claim from a configurable expiry setting; an expired token is rejected
13. Every request validation failure returns 422 with `{ "error": "VALIDATION_ERROR", "message": ... }` through a `RequestValidationError` handler in `api/error_handlers.py`, never FastAPI's default `detail` list

Slices (8 commits):

| Slice | Behaviours | Commits |
|---|---|---|
| A. Registration and validation error shape | 1, 2, 3, 4, 9, 13 | red + green |
| B. Login and token | 5, 6, 12 | red + green |
| C. Protected routes, admin guard, `/me` | 7, 8, 11 | red + green |
| D. Admin seed script | 10 | red + green |

**Prompt:**
> Do Phase 2 from PLAN.md using strict TDD as described in CLAUDE.md. Work slice by slice (A to D). For each slice: write all of its failing tests, run them, show me the failures, give me one red COMMIT CHECKPOINT and wait; then implement the minimum, run the suite, give me one green COMMIT CHECKPOINT and wait. Stay within 8 commits; add a refactor checkpoint only if clearly needed. End with a PUSH CHECKPOINT. Unit-test AuthService with a fake UserRepository; integration-test the endpoints `POST /api/auth/register` and `POST /api/auth/login`. Pause after slice B so I can review.

---

## Phase 3: Events CRUD (TDD)

Model: `id`, `code` (unique), `name`, `venue`, `category` (enum: concert, conference, sports, theatre), `starts_at` (UTC datetime), `ticket_price_cents`, `seats_available`, `created_at`, `updated_at`, `deleted_at` (nullable, set when the event is archived).

Database constraints (in the model and migration): unique `code`, CHECK `seats_available >= 0`, CHECK `ticket_price_cents >= 0`.

Behaviours:

1. Admin creates an event via `POST /api/events` (201)
2. Non-admin gets 403 on create; no token gets 401
3. Creating with an existing `code` returns 409 with a clear message
4. Validation: price >= 0, seats >= 0, non-empty name/venue/code, valid category. Invalid input returns 422 with `VALIDATION_ERROR`. The database also rejects a negative price or negative seats inserted directly (CHECK constraint test)
5. `GET /api/events` returns only upcoming events (starts_at > now), ordered by date; requires login
6. `PUT /api/events/{id}` updates fields (admin only); 404 for unknown id
7. Updating to a code used by **another** event returns 409; keeping its own code is fine
8. `DELETE /api/events/{id}` (admin only) returns 204 and soft-deletes the event (`deleted_at` set, row kept); 404 for an unknown or already archived id
9. `GET /api/events/{id}` returns one event (any logged-in user) and 404 for unknown id; used to prefill the admin edit form
10. Every event response includes all required fields: id, code, name, venue, category, starts_at, ticket price, seats_available
11. Archived events are hidden: not in `GET /api/events`, and `GET /api/events/{id}` and `PUT /api/events/{id}` return 404 for them

(The 409 rule for deleting an event that has confirmed bookings is tested in Phase 5, once bookings exist. Archived events are excluded from search in Phase 4.)

Slices (9 commits):

| Slice | Behaviours | Commits |
|---|---|---|
| Model and migration (with CHECK constraints and `deleted_at`) | none | 1 chore |
| A. Create with validation and unique code | 1, 2, 3, 4 | red + green |
| B. List upcoming and get one | 5, 9, 10 | red + green |
| C. Update with code uniqueness | 6, 7 | red + green |
| D. Soft delete and hidden archived events | 8, 11 | red + green |

**Prompt:**
> Do Phase 3 from PLAN.md with strict TDD per CLAUDE.md. Create the Event model and Alembic migration first, with a chore COMMIT CHECKPOINT. Then go slice by slice (A to D), one red and one green checkpoint per slice. EventService depends on an EventRepository Protocol and the Clock. Use FixedClock in tests for the "upcoming" rule. Stay within 9 commits. Pause after slice B. End with a PUSH CHECKPOINT.

---

## Phase 4: Search (TDD)

`GET /api/events/search` with optional query params: `name` (case-insensitive partial), `venue` (case-insensitive partial), `category`, `date_from`, `date_to` (dates, UTC, both inclusive; `date_to` covers the whole day up to 23:59:59.999999), `min_price`, `max_price` (both inclusive). All filters combine with AND. Only upcoming, non-archived events.

Behaviours: each filter works on its own, then:
- `name` and `venue` match ignoring case and as partial text (`JAZZ` finds "Late Night Jazz")
- Boundary tests: an event exactly on `date_from`, one at 23:59 on `date_to`, one at 00:00 the day after `date_to` (excluded); an event priced exactly `min_price` and one exactly `max_price` (both included)
- Combined filters work together
- `date_from > date_to` or `min_price > max_price` is rejected with 422 `VALIDATION_ERROR` and a clear message; `date_from == date_to` and `min_price == max_price` are valid
- No params, or empty params (`?name=&venue=`), return all upcoming events
- Archived (soft-deleted) events never appear in results
- No matches returns an empty list, not 404
- `GET /api/events/search` is never captured by the `/api/events/{id}` route (route order test)
- Search requires a token (401 without)

Slices (6 commits):

| Slice | Behaviours | Commits |
|---|---|---|
| A. Text and category filters | name, venue (case-insensitive partial), category | red + green |
| B. Range filters | date range, price range, inclusive boundaries, invalid range errors | red + green |
| C. Combined and edge cases | combined filters, no or empty params, no matches, archived hidden, route order, 401 | red + green |

**Prompt:**
> Do Phase 4 from PLAN.md with strict TDD per CLAUDE.md. Put the filter building in the repository behind a `EventSearchCriteria` value object so the service stays clean. One red and one green checkpoint per slice (A to C). Stay within 6 commits. End with a PUSH CHECKPOINT.

---

## Phase 5: Bookings (TDD, the most important phase)

Model: `id`, `user_id`, `event_id`, `tickets`, `unit_price_cents`, `total_price_cents`, `status` (confirmed | cancelled), `booked_at`, `cancelled_at` (nullable).

Database constraints (in the model and migration): foreign keys to `users` and `events`, CHECK `tickets >= 1`, CHECK `total_price_cents >= 0`, indexes on `bookings.user_id` and `bookings.event_id`.

Behaviours for `POST /api/events/{id}/book` with `{ "tickets": n }`:

1. Successful booking returns 201 with the booking record; seats_available decreases by n
2. Total price = ticket price at booking time x tickets (stored, not recomputed)
3. Tickets of 0, negative, decimal (2.5) or non-number are rejected; seats unchanged
4. Tickets greater than seats_available rejected with 409; seats unchanged
5. Booking an event whose start time has passed is rejected; seats unchanged
6. Booking an unknown or archived event returns 404
7. Booking a sold-out event (0 seats) is rejected
8. Changing the event price later does not change existing bookings' totals
9. Seat decrement is atomic (conditional UPDATE + rowcount check). Primary test is deterministic: read the event, let a competing booking take the last seats, then book with the stale read and assert the conditional UPDATE rejects it and seats never go negative. At most one extra threaded test with separate sessions and SQLite `busy_timeout` set on every connection; it must not be flaky

`POST /api/events/{id}/add-seats` with `{ "seats": n }`:

10. Admin adds seats; seats_available increases by n
11. Non-admin gets 403; n must be a positive integer

`GET /api/bookings/me`:

12. Returns only the logged-in user's bookings (confirmed and cancelled), newest first, with event summary

`POST /api/bookings/{id}/cancel`:

13. Owner cancels before event start: status becomes cancelled, `cancelled_at` set, seats returned to the event
14. Another user cannot cancel it (403); seats unchanged
15. Cancelling after the event has started is rejected; seats unchanged
16. Cancellation is atomic: `UPDATE bookings SET status = 'cancelled' WHERE id = :id AND status = 'confirmed'`, check `rowcount`, and restore seats only if exactly 1 row changed, all in one transaction. Cancelling an already cancelled booking returns 409, and cancelling the same booking twice restores the seats only once
17. Unknown booking id returns 404

`DELETE /api/events/{id}` with bookings:

18. Deleting an event that has confirmed bookings is rejected with 409 and a clear message (only the booking owner can cancel, so the event can be deleted once every booking on it has been cancelled by its owner; admins have no cancel override, decided 2026-12-12). An event with only cancelled bookings is soft-deleted, and those bookings still appear in `GET /api/bookings/me` with their event summary. Document this in README.

Integrity and transactions:

19. Rollback: a failure forced after the seat decrement (for example the booking insert raises) leaves both `seats_available` and the bookings table unchanged
20. The database rejects a booking with `tickets < 1`, a negative `total_price_cents`, an unknown `user_id` or an unknown `event_id` inserted directly (CHECK and foreign key tests)

Slices (10 commits; the Booking model and migration go into slice A's green commit):

| Slice | Behaviours | Commits |
|---|---|---|
| A. Successful booking, booking record, DB constraints | 1, 2, 8, 20 | red + green |
| B. Ticket validation and unknown or sold-out events | 3, 4, 6, 7 | red + green |
| C. Past events, atomic seats, rollback | 5, 9, 19 | red + green |
| D. Add seats and my bookings | 10, 11, 12 | red + green |
| E. Cancellation and delete-with-bookings rule | 13, 14, 15, 16, 17, 18 | red + green |

**Prompt:**
> Do Phase 5 from PLAN.md with strict TDD per CLAUDE.md. Put the Booking model and migration in slice A's green commit. BookingService depends on BookingRepository, EventRepository and Clock. Every rule must be enforced in the service and tested at both unit level (fakes) and integration level (real SQLite). Make the seat change and booking write happen in one transaction, and the status flip and seat return happen in one transaction. Concurrency tests must be deterministic; at most one threaded test. One red and one green checkpoint per slice (A to E), exactly 10 commits. Pause after slices A, C and E so I can review. End with a PUSH CHECKPOINT.

---

## Phase 6: Backend hardening

- Consistent error body via exception handlers; test one case per domain error (the `RequestValidationError` handler already exists from Phase 2)
- CORS configured from env (frontend origin)
- OpenAPI summaries, tags and response models filled in
- Coverage report: aim for 90%+, add tests only for meaningful untested branches
- ruff + mypy clean

**Prompt:**
> Do Phase 6 from PLAN.md. Show me the coverage report and list uncovered lines before adding any test. Add tests only where they verify real behaviour. Use at most 3 checkpoints: `test:` for the added tests (red if any fail), `feat:` or `fix:` for error handling, CORS and OpenAPI, and `refactor:` only if needed. End with a PUSH CHECKPOINT.

---

## Phase 7: Frontend (React + Tailwind)

### 7A. Design direction (decide this first, before any component)

The PDF says: "This is a chance to show your creativity. The application should be visually appealing, responsive, and provide a great user experience." Treat this as a graded requirement.

- **Concept**: a ticket-themed UI. Event cards styled like real tickets (perforated edge between the info and the price stub, notched corners via CSS3 masks), category shown as a coloured stamp.
- **Design tokens** in `tailwind.config`: one brand colour, one accent, neutrals, success/warning/danger, plus one colour per category (concert, conference, sports, theatre). Consistent radius, shadows and spacing scale.
- **Typography**: one display font for headings, one clean sans for body (for example from Google Fonts or Fontsource), clear size scale.
- **Hero** on the dashboard with a short tagline and the search bar front and centre.
- **Dark mode** toggle, remembered in `localStorage`, respecting the system setting by default.
- **Motion**: subtle hover lift on cards, dialog fade/scale, skeleton shimmer. Respect `prefers-reduced-motion`.
- **Responsive**: mobile first. 1 column on phones, 2 on tablets, 3 to 4 on desktop. Filters collapse into a slide-over panel on mobile. Navbar becomes a hamburger menu on mobile. Admin table becomes cards on mobile.
- **Accessibility**: semantic HTML5, visible focus rings, labels on every input, keyboard-operable dialogs with focus trap and Escape to close, colour contrast AA, `aria-live` for toasts. Target Lighthouse accessibility 90+.

### 7B. UX details (each must exist)

- Event card shows name, venue, category stamp, formatted local date and time, "starts in 3 days" relative label, price, and a seats-left bar that turns amber when low and shows "Sold out" at 0
- Book button disabled with a visible reason: "Sold out" or "Event started"
- Book and Cancel buttons disabled while their request is in flight, so a double click never sends two requests
- Booking dialog: quantity stepper (minus/plus and typed input) limited to 1 to seats available, live total price, inline validation, confirm button with loading state
- After booking: success toast, seats updated on screen immediately (invalidate queries), link to "My Bookings"
- My Bookings: tabs or filter for Upcoming / Past / Cancelled, status badge, total paid, booked on date. "Cancel" shown only on confirmed bookings for events not yet started, with a confirm dialog
- Admin: event form with inline validation and server error display (for example duplicate code shows under the code field), delete confirm dialog naming the event, "Add seats" dialog
- Loading skeletons on every list, friendly empty states with an action ("No events match your filters. Clear filters"), error state with retry
- Toasts for every success and failure, using the backend's error message
- Prices formatted as currency, dates in the user's locale
- 404 page and 403 page with a way back home

### 7C. Build steps (the checklist of what gets built)

1. Scaffold with Vite (React + TS), Tailwind, React Router, TanStack Query, Vitest, RTL, MSW; design tokens, fonts and base layout (chore)
2. API client: base URL from `VITE_API_URL`, JWT attached, typed errors from the backend error body, 401 handler
3. Session: `AuthProvider` with login, logout, restore via `GET /api/auth/me` on start, auto logout at token `exp`, cross-tab logout via the `storage` event, query cache cleared on logout
4. Routing: route table from CLAUDE.md, `RequireAuth`, `RequireAdmin`, `GuestOnly` guards, redirect back to the requested page after login, lazy-loaded admin routes, error boundaries, 404 and 403 pages, navbar with active links and role-aware items
5. Register and Login pages
6. Events dashboard with hero and ticket-style cards
7. Search and filter bar synced with the URL query string
8. Booking dialog and disabled states
9. My Bookings page with cancel flow
10. Admin: manage events table, create and edit form, delete, add seats
11. Polish pass: dark mode, mobile nav and filter panel, animations, empty and error states, accessibility check
12. SPA rewrite config for deployment (`vercel.json` or `_redirects`)

Slices (10 commits, one prompt per slice):

| Slice | Steps | Commits |
|---|---|---|
| F1. Scaffold, design tokens, layout, API client | 1, 2 | 1 chore |
| F2. Session, routing, guards, login and register | 3, 4, 5 | red + green |
| F3. Dashboard and search/filter | 6, 7 | red + green |
| F4. Booking dialog and My Bookings with cancel, no double submit | 8, 9 | red + green |
| F5. Admin pages | 10 | red + green |
| F6. Polish, dark mode, mobile, SPA rewrites | 11, 12 | 1 feat |

Tests to include for routing and session: unauthenticated user visiting `/bookings` is sent to `/login` and returned to `/bookings` after login; normal user visiting `/admin/events` sees 403; logged-in user visiting `/login` goes to `/`; an API 401 logs the user out; an expired token logs the user out; logout clears data from the screen. For F4: clicking Book or Cancel twice while the request is pending sends only one request, and the button is disabled until it settles.

**Prompt:**
> Do Phase 7 slice F<N> from PLAN.md. Follow sections 7A and 7B for design and UX, and the routing and session rules in CLAUDE.md. For F2 to F5: write the slice's tests first with RTL + MSW (one red COMMIT CHECKPOINT, wait), then build the whole slice (one green COMMIT CHECKPOINT, wait). F1 and F6 get one checkpoint each. No extra refactor checkpoints unless clearly needed. Keep fetching in hooks under `src/features/*/api`. No comments in code, simple clear names. At the end, tick the matching items in REQUIREMENTS.md and include them in the last checkpoint. After F3 and after F6, give me a PUSH CHECKPOINT.

Push points in Phase 7: after F3 (half the frontend) and after F6 (frontend done).

---

## Phase 8: CI/CD and deployment

**CI (GitHub Actions, `.github/workflows/ci.yml`)**
- Backend job: uv sync, ruff, mypy, pytest with coverage, upload `htmlcov` as an artifact
- Frontend job: npm ci, lint, vitest with coverage, build
- Runs on push and pull requests; add the status badge to README

**Deployment (live link = brownie points)**
- Frontend: Vercel or Netlify, `VITE_API_URL` env var
- Backend: Dockerfile for FastAPI. SQLite needs a **persistent disk**, otherwise the database resets on every redeploy or restart. Use a host that supports a volume (for example Fly.io with a volume, or Railway with a volume). Run `alembic upgrade head` and the admin seed on startup.
- CD: deploy job runs only on `main` after CI passes (or use the host's GitHub integration)
- Seed a few demo events so reviewers see data immediately; put demo user and demo admin credentials in README (demo-only accounts)

**Prompt:**
> Do Phase 8 from PLAN.md. Create the CI workflow, a production Dockerfile for the backend, and deployment config for [host]. Explain each secret I need to set and where. Never put a secret in a file that gets committed. Exactly 3 checkpoints: CI workflow, Dockerfile, deploy config. End with a PUSH CHECKPOINT, then wait while I confirm CI is green and the deploy works.

---

## Phase 9: README, test report, prompts, submission

README sections:
1. Project overview and feature list
2. Live demo links + demo credentials
3. Tech stack and architecture diagram (layers + folder structure), key design decisions (price snapshot, atomic seats and atomic cancellation, rollback, CHECK constraints, Clock, domain errors, soft delete and the delete-with-bookings rule, search semantics, why SQLite)
4. Local setup: backend and frontend, step by step, plus env vars table and a security note: the JWT is kept in `localStorage` for this assignment; in production an HttpOnly, Secure, SameSite cookie would be the better choice
5. API reference table (all endpoints, auth requirement, every status code and error code, including 422 `VALIDATION_ERROR` for all validation failures) and link to `/docs`
6. Running tests + **Test report** (paste pytest and vitest summary output and coverage %; also commit `docs/test-report.md`)
7. Screenshots (`docs/screenshots/`): login, dashboard, search, booking dialog, my bookings, admin form, mobile view
8. **My AI Usage** (mandatory): tools used (Claude Code, Claude chat for planning), how you used each, what you wrote or changed yourself, where the AI was wrong and how you caught it, reflection on impact

Checkpoints in this phase (3 to 4): README, `docs/test-report.md` with screenshots, any gap fixes from the final review, then the last prompts export. Final push after that.

Before submitting, ask Claude Code: "Go through REQUIREMENTS.md line by line and verify each item against the code, tests and README. List anything missing or partial." Fix every gap.

Final checklist:
- [ ] Every AI-assisted commit has the `Co-authored-by` trailer
- [ ] Red/green/refactor pattern clearly visible in `git log --oneline` for backend
- [ ] `prompts/` contains every session, raw and unedited (Claude Code `.jsonl` files, plus the share link or export of the planning chat)
- [ ] Only credentials, personal info and local paths redacted in prompts
- [ ] No `.env` or `.db` committed
- [ ] Fresh clone + README steps work end to end
- [ ] CI green on `main`, live app working
- [ ] Submit the public GitHub link (or `git bundle create shail-patel.bundle --all` + `git bundle verify`)
