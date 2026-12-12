# AI Prompt Log


## Log

### 2026-12-11 - Working agreement and Phase 0 repository setup
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > Read CLAUDE.md, PLAN.md and REQUIREMENTS.md fully and follow them for the
  > whole project. Do one phase at a time, in order, starting with Phase 0. At
  > every COMMIT CHECKPOINT, stop and wait; when I reply "committed", continue
  > with the next step of the same phase. At the end of each phase, show the
  > PUSH CHECKPOINT and stop; when I reply "phase <N> committed" or "phase <N>
  > pushed", start the next phase automatically. Never run git add, commit or
  > push yourself. Phase 0 now: create .gitignore (Python, Node, .env, *.db,
  > *.sqlite, htmlcov/, coverage/, tool caches, node_modules/, dist/,
  > .DS_Store, .commit-msg.txt), create prompts/.gitkeep, check git, python3
  > (3.12+), uv, node (20+) and npm and give install commands for anything
  > missing, no backend or frontend code yet, write the commit message
  > "chore: initial repository with project guidelines" with the co-author
  > trailer to .commit-msg.txt, and end with "PHASE 0 COMPLETE" and the git
  > init, remote, add, commit and push commands for me to run.
- **Outcome:** `.gitignore` and `prompts/.gitkeep` created. Toolchain check
  found everything installed except that the default Node was v18; advised
  switching the nvm default to the installed v20. I ran the git commands
  myself.

### 2026-12-11 - Phase 1: backend scaffold
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:** (started by replying "phase 0 committed"; driven by the Phase 1
  prompt in PLAN.md)
  > Read CLAUDE.md and PLAN.md. Do Phase 1 only. Scaffold `backend/` with uv:
  > FastAPI, SQLAlchemy 2.0, Alembic, pydantic-settings, PyJWT, bcrypt,
  > pytest, pytest-cov, httpx, ruff, mypy. Create the folder layout from
  > CLAUDE.md with empty modules, an app factory `create_app()`, Settings
  > loaded from env with `.env.example`, a SQLite engine with
  > `PRAGMA foreign_keys=ON`, a `Clock` protocol with `SystemClock` and
  > `FixedClock`, and pytest fixtures that give each integration test a fresh
  > temporary SQLite file and a TestClient with the clock overridable. Add one
  > smoke test for `GET /api/health`. Configure ruff and mypy in pyproject.
  > Give me exactly 2 COMMIT CHECKPOINTS. End with a PUSH CHECKPOINT.
- **Outcome:** Scaffold, settings, SQLite engine with the foreign key pragma,
  clock, fixtures and the health smoke test in place; ruff and mypy strict
  clean. Smoke run confirmed `/api/health` and `/docs`. I committed with my
  own messages and pushed after replying "phase 1 pushed".

### 2026-12-11 - Phase 2: authentication (TDD)
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:** (started by replying "phase 1 pushed"; driven by the Phase 2
  prompt in PLAN.md)
  > Do Phase 2 from PLAN.md using strict TDD as described in CLAUDE.md. Work
  > slice by slice (A to D). For each slice: write all of its failing tests,
  > run them, show me the failures, give me one red COMMIT CHECKPOINT and
  > wait; then implement the minimum, run the suite, give me one green COMMIT
  > CHECKPOINT and wait. Stay within 8 commits. Unit-test AuthService with a
  > fake UserRepository; integration-test the endpoints. Pause after slice B
  > so I can review.
- **Outcome:** Registration, login with JWT, protected routes, admin guard,
  `GET /api/auth/me` and an idempotent admin seed script, each as a red and a
  green commit. The seed script refuses to promote an existing normal user.
  58 tests passing, 98% coverage.

#### Follow-up - tighter rules in the planning docs
- **Prompt:**
  > Update CLAUDE.md, PLAN.md and REQUIREMENTS.md with these changes. Do not
  > change any code yet. (1) Cancellation is atomic with a conditional UPDATE
  > on status and a rowcount check, restoring seats only once. (2) Add a
  > rollback test for a failure after seat deduction. (3) Concurrency tests:
  > the primary one is deterministic (stale read rejected); at most one
  > threaded test with busy_timeout. (4) DB CHECK constraints and indexes on
  > bookings, with tests. (5) Event deletion: 409 with confirmed bookings,
  > otherwise soft delete with deleted_at; archived events hidden. (6) Search
  > semantics: case-insensitive partial name and venue, inclusive dates and
  > prices, with boundary tests. (7) A RequestValidationError handler so all
  > validation errors use the same error body. (8) Disable Book and Cancel
  > buttons while a request is in flight. (9) README note on localStorage vs
  > HttpOnly cookies. (10) Only tick REQUIREMENTS.md items when a test or
  > file proves them. Keep every phase within the commit budget.
- **Outcome:** All ten rules placed in the matching phases and slices. I
  chose not to make a separate docs commit, so the changes went out with the
  next green commit.

#### Follow-up - slice C red commit
- **Prompt:**
  > this part not needed commit so i am going to skip so continue..
- **Outcome:** Claude Code pointed out that CLAUDE.md keeps red and green as
  separate commits and that skipping the red commit would hide the failing
  tests from the history. I committed the red step after all.

### 2026-12-12 - Phase 3: events CRUD (TDD)
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:** (started by replying "will do it latter" to the transcript
  reminder; driven by the Phase 3 prompt in PLAN.md)
  > Do Phase 3 from PLAN.md with strict TDD per CLAUDE.md. Create the Event
  > model and Alembic migration first, with a chore COMMIT CHECKPOINT. Then go
  > slice by slice (A to D), one red and one green checkpoint per slice.
  > EventService depends on an EventRepository Protocol and the Clock. Use
  > FixedClock in tests for the "upcoming" rule. Stay within 9 commits. Pause
  > after slice B.
- **Outcome:** Event model with CHECK constraints and a UTC datetime column
  type, then create, list upcoming, get, update and soft delete. Archived
  codes stay reserved so the unique constraint never turns into a 500.

#### Follow-up - Claude commits and pushes from now on
- **Prompt:**
  > i am allowing you to do commit and push from now do not change anything
  > on previous commit that i have made and commit should look like this short
  > and simple and also mention something manually added by me so it not look
  > like fully generated by AI
- **Outcome:** From this point Claude Code ran `git commit` and `git push`
  itself with short messages and the co-author trailer, and never rewrote
  earlier commits. Commit bodies only credit me with things I actually did
  (the rules I wrote in CLAUDE.md and PLAN.md, and my review decisions).

### 2026-12-12 - Phase 4: search (TDD)
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > Start Phase 4
  (driven by the Phase 4 prompt in PLAN.md: put the filter building in the
  repository behind an `EventSearchCriteria` value object, one red and one
  green checkpoint per slice A to C, within 6 commits)
- **Outcome:** `GET /api/events/search` with case-insensitive partial name
  and venue (LIKE wildcards escaped), exact category, inclusive whole-day
  date range and inclusive price range in cents; reversed ranges return 422.
  Slice C's edge-case tests already passed on the earlier code, so it got a
  single `test:` commit. 139 tests passing.

### 2026-12-12 - Phase 5: bookings (TDD)
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > Start Phase 5
  (driven by the Phase 5 prompt in PLAN.md: BookingService depends on
  BookingRepository, EventRepository and Clock; seat change and booking write
  in one transaction; deterministic concurrency tests; pause after slices A,
  C and E)
- **Outcome so far:** Slice A: booking with a stored price snapshot, the
  Booking model and migration with foreign keys, CHECK constraints and
  indexes, and seats taken with a conditional UPDATE. Slice B: invalid ticket
  counts, over-booking, sold-out, unknown and archived events rejected with
  seats unchanged. 169 tests passing, 99% coverage.

#### Follow-up - slice C: past events, atomic seats and rollback
- **Prompt:**
  > Continue
  (slice C of the Phase 5 prompt in PLAN.md)
- **Outcome:** Booking a started event returns 400 EVENT_ALREADY_STARTED.
  The service rolls back when the conditional seat UPDATE changes no row or
  the booking insert fails. Deterministic stale-read test, rollback test,
  busy_timeout on every connection, and one threaded test that passed 30 runs
  in a row. 179 tests passing.

#### Follow-up - slice D: add seats and my bookings
- **Prompt:**
  > Continue
  (slice D of the Phase 5 prompt in PLAN.md)
- **Outcome:** Admin-only `POST /api/events/{id}/add-seats` adds seats with
  one UPDATE (positive whole numbers only), and `GET /api/bookings/me` lists
  the user's own bookings newest first with an event summary. 199 tests
  passing.

#### Follow-up - slice E: cancellation and the delete rule
- **Prompt:**
  > Continue
  (slice E of the Phase 5 prompt in PLAN.md)
- **Outcome:** Owner-only cancellation before the event starts, with the
  status flipped by a conditional UPDATE and seats returned in the same
  transaction; a second cancel returns 409 and seats come back once, also
  from a stale read. Deleting an event with confirmed bookings returns 409.
  Two of the new cancel tests first failed with 401 because they moved the
  test clock past the 60 minute token expiry; the tests were corrected in
  the green commit. 216 tests passing, 33 more REQUIREMENTS.md items ticked.

#### Follow-up - who can cancel a booking
- **Prompt:**
  > Keep owner-only
- **Outcome:** I decided admins get no cancel override, matching the
  assessment rule that only the user who made a booking can cancel it. An
  event with confirmed bookings stays undeletable until those users cancel.
  PLAN.md updated; the README will explain this limit.

### 2026-12-12 - Phase 6: backend hardening
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > Go ahead
  (approving the Phase 6 plan Claude Code proposed after showing the
  coverage report, per the Phase 6 prompt in PLAN.md: show coverage and
  uncovered lines before adding any test, at most 3 checkpoints)
- **Outcome:** One test commit, then one fix commit. Event code clashes that
  only the database catches now return 409 instead of 500; unknown URLs,
  wrong methods and unexpected errors use the `{error, message}` body
  (the 500 hides internal details); unknown-email logins check a dummy
  bcrypt hash so timing does not reveal which emails exist; every router
  documents 422 with the error schema. 228 tests passing, 99% coverage.

### 2026-12-12 - Phase 7: frontend
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > Start Phase 7
  (driven by the Phase 7 prompt in PLAN.md, one slice at a time, F1 to F6,
  following the design direction in 7A and the UX list in 7B)
- **Outcome (F1):** Vite + React + TypeScript app with Tailwind v4 design
  tokens (brand violet, coral accent, ink neutrals, one colour per
  category), self-hosted Inter and Bricolage Grotesque fonts, an accessible
  app shell, and a typed API client that attaches the JWT, turns the
  backend error body into an `ApiError` and reports 401s. Node 20 is pinned
  in `.nvmrc` because Vite 8 no longer runs on Node 18.
- **Outcome (F2):** Session and routing. `AuthProvider` sits on a small
  external session store (the linter's React rules ruled out refs and
  mutated state), restores the session through `GET /api/auth/me`, logs out
  on token expiry, on any 401 and across tabs, and clears the query cache.
  Route guards, lazy admin route, 403/404 pages, navbar and the login and
  register pages. 21 tests red first, then green.
- **Outcome (F3):** Events dashboard: hero with search, category chips and
  filters kept in the URL (prices typed in dollars, sent in cents),
  ticket-shaped cards with notched corners, category stamp, relative start
  time, low-seat and sold-out states, skeleton, empty and error states.
  The backend has no total-seat field, so the seat bar shows seats left on
  a fixed scale. 23 tests red first, then green; 59 frontend tests passing.

#### Follow-up - slice F4
- **Prompt:**
  > Continue with F4
- **Outcome:** Booking dialog (quantity stepper limited to the seats left,
  inline validation, live total, "You're going!" confirmation with a link to
  My Bookings, seats refreshed on screen) and the My Bookings page (Upcoming,
  Past and Cancelled tabs, cancel only on upcoming confirmed bookings, with a
  confirm dialog). Book and Cancel ignore a second click while the request
  is in flight. The sold-out seats text became "No seats left" so the
  disabled button carries the "Sold out" reason. 16 tests red first, then
  green; 78 frontend tests passing.

#### Follow-up - slice F5
- **Prompt:**
  > Continue with F5
- **Outcome:** Admin pages: a manage events table that turns into cards on
  phones, a create and edit form (inline validation, focus on the first
  error, duplicate code shown under the code field, local time sent as UTC,
  price sent in cents), a delete confirmation naming the event with the
  server's reason shown when it has bookings, and an add seats dialog.
  `eventForm.ts` was renamed to `eventFormRules.ts` because macOS treats it
  and `EventForm.tsx` as the same file. 11 tests red first, then green;
  92 frontend tests passing.

#### Follow-up - slice F6 and "finish it"
- **Prompts:**
  > Continue with F6

  > do not ask for continue every time finish it
- **Outcome:** Dark mode (saved choice, follows the system by default, no
  flash on load), a mobile menu, a slide-over filter panel on phones, an
  accent button variant, colours adjusted to WCAG AA contrast (coral button
  text, category stamps, status and warning text), and SPA rewrites in
  `frontend/vercel.json` and `public/_redirects`. Checked in the browser at
  375, 768 and 1280 px and in dark mode; the check found the Search button
  rendering purple and the filter panel ignoring Escape, both fixed. A
  token-expiry test was flaky (1 second token, expiry rounded down to the
  second), so it now uses 2 seconds. 100 frontend tests passing.

### 2026-12-12 - Phase 8: CI, Docker and deployment config
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:** No new prompt; continued under "do not ask for continue every
  time finish it".
- **Outcome:** GitHub Actions CI with backend (ruff, format, mypy, alembic
  drift check, pytest with a 90% coverage gate), frontend (oxlint, Vitest
  coverage, build) and a Docker job that builds the image and checks
  `/api/health`. Production Dockerfile with a start script that migrates and
  seeds the admin. `fly.toml` with a volume for SQLite, a deploy workflow that
  waits for CI and skips without `FLY_API_TOKEN`, and `docs/DEPLOYMENT.md`
  listing every secret. CI green on main. Docker was not running locally, so
  the image is verified in CI instead; the start script was run locally.

### 2026-12-12 - Phase 9: README, test report and final review
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:** No new prompt; same instruction as above.
- **Outcome:** Screenshots captured from the running app (desktop, phone,
  dark mode, admin), `docs/test-report.md`, and the README with features,
  architecture, design decisions, setup, env vars, API and error tables, test
  report, known limits and My AI Usage. The final review found the dialog
  focus trap, booking tab arrow keys and route error page had no tests, so 8
  tests were added (108 frontend tests, 96.95% coverage). REQUIREMENTS.md
  ticked with proof; items only I can do (prompts export, deployment,
  interview, repository history checks) left open.

### 2026-12-12 - Test accounts and admin guide
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > how to access admin side and build something like this and add it in
  > readme file: (pasted the "Test accounts" table from my car dealership
  > README, with an admin and a user, seeded passwords hashed with bcrypt)
- **Outcome:** `scripts/seed_demo.py`, built red then green (5 tests):
  `admin@encore.test` / `Admin123!` and `user@encore.test` / `User123!`,
  hashed through the same auth service as registration, plus six sample
  events, safe to re-run. README gained "Test accounts" and "Using the admin
  side"; production still seeds its admin only from environment secrets.
  233 backend tests passing.

### 2026-12-12 - Deploying on Vercel only
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompts:**
  > help me deploy it on fly.io and vercel

  > i have account on vercel: https://vercel.com/vgpatel124-4101s-projects

  > i am not able to do with fly.io so we need to go only with vercel so for
  > that if we need to change database to sqllite to postgresql then do it or
  > any other way is there then do it but only with vercel

  > how to logged in in vercel cli
- **Outcome:** Production moved to PostgreSQL on Neon (Vercel cannot keep a
  SQLite file); local development and tests stay on SQLite. Built red then
  green: hosted `postgres://` URLs converted to psycopg, SQLite pragmas only
  on SQLite, a portable duplicate code check, and `TEST_DATABASE_URL` to run
  every test on a fresh Postgres database (235 pass on Postgres, also in a
  new CI job). Backend added as a Vercel Python function, Fly.io files
  removed. I logged in to the Vercel CLI and accepted Neon's terms myself;
  Claude created both projects, set the secrets, migrated and seeded Neon,
  fixed the frontend output folder, set CORS and checked the live API. Live
  at https://encore-olive-omega.vercel.app with the demo accounts.

### 2026-12-12 - README in the style of my earlier project
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > https://github.com/vgpatel124/car-dealership-inventory/blob/main/README.md
  > write our readme file like this
- **Outcome:** README restructured to match my car dealership project, with
  the error table and design decisions kept because the assessment needs them.

### 2026-12-12 - Continuous deployment
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompts** (the first is an excerpt, the full text is in the chat history):
  > Review and implement the missing Continuous Deployment (CD) part of this
  > project. [...] Use Vercel's Git integration for deployments. Gate
  > production with Vercel Deployment Checks so a production deployment is only
  > promoted after the required GitHub Actions checks pass. [...] Database
  > migrations must never run in the Vercel build. [...] First inspect and
  > propose the implementation. Do not modify files until I approve.

  > i am allowing you do it

  > You do steps 2 to 5

  > Yes, add the gate
- **Outcome:** A push to `main` now runs CI, migrates Neon, and only then goes
  live on Vercel. I approved the plan, added the database secret, turned on
  Neon preview branches and gave Vercel access to the repository. Claude wrote
  the workflow and the `DATABASE_POOL` setting (red then green), and set up the
  Vercel projects and checks. A failing commit was held back as planned. The
  first good commit was held back too, because Vercel never registered the
  migration job, so a final `Ready for production` job was added. After that
  the next push was promoted. 241 backend tests passing.

### 2026-12-12 - Prompt log for this project
- **Tool/Model:** Claude Code + Claude Opus 5.5
- **Prompt:**
  > https://github.com/vgpatel124/car-dealership-inventory/blob/main/PROMPTS.md
  > see how previously i have added prompts in prompts.md exactly same do for
  > this project
- **Outcome:** This file, in the same format as my earlier project, built
  from this project's chat transcript. Em dashes in the template were
  replaced with hyphens because CLAUDE.md bans em dashes in docs.
