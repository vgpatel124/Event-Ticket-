# REQUIREMENTS.md: Assessment Requirement Checklist

Every requirement from "TDD Kata: Event Ticket Booking System" (Incubyte), plus the extra points they flagged. Claude Code ticks an item only when a test or file proves it, and writes that proof (test name or file path) next to it. Intent, partial work or a plan never counts as proof; without proof the item stays unticked.

Format: `- [x] requirement | proof: tests/integration/test_bookings.py::test_rejects_zero_tickets`

---

## 1. Backend: technology and database

- [x] Backend built with Python + FastAPI (one of the allowed stacks) | proof: backend/app/main.py::create_app, tests/integration/test_health.py::test_health_endpoint_reports_ok
- [x] Connects to a real database (SQLite file). App does not use an in-memory database | proof: backend/app/core/config.py (SQLite file by default locally), live app on Neon PostgreSQL via DATABASE_URL; tests/conftest.py uses a temp SQLite file or a fresh Postgres database per test
- [x] RESTful API design (resource URLs, correct HTTP methods and status codes) | proof: backend/app/*/router.py (resource paths, POST 201, DELETE 204, 4xx per CLAUDE.md table), tests/unit/test_error_mapping.py, tests/integration/test_hardening.py

## 2. Authentication

- [x] Users can register: `POST /api/auth/register` | proof: tests/integration/test_auth_register.py::test_register_returns_201_with_the_new_user_and_no_password, ::test_register_rejects_a_duplicate_email_with_409, ::test_register_stores_the_password_as_a_bcrypt_hash
- [x] Users can log in: `POST /api/auth/login` | proof: tests/integration/test_auth_login.py::test_login_returns_a_bearer_token_and_the_user, ::test_login_gives_the_same_401_for_unknown_email_and_wrong_password
- [x] Token-based authentication with JWT | proof: backend/app/core/tokens.py::JwtTokenService, tests/unit/test_token_service.py, tests/integration/test_auth_login.py::test_login_token_expires_after_the_configured_minutes
- [x] JWT secures the protected endpoints (401 without or with invalid token) | proof: backend/app/auth/dependencies.py::get_current_user, tests/integration/test_auth_me.py::test_me_rejects_a_request_without_a_token, ::test_me_rejects_a_tampered_token, ::test_me_rejects_an_expired_token
- [x] Admin role exists and admin-only endpoints reject normal users (403) | proof: backend/app/auth/dependencies.py::require_admin, tests/integration/test_admin_guard.py::test_admin_route_rejects_a_normal_user_with_403, tests/integration/test_seed_admin.py::test_seed_admin_creates_an_admin_who_can_log_in

## 3. Events endpoints (all protected)

- [x] `POST /api/events` adds a new event, admin only | proof: tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field, ::test_normal_user_cannot_create_an_event, ::test_create_event_without_a_token_returns_401
- [x] `GET /api/events` lists all upcoming events | proof: tests/integration/test_events_read.py::test_list_events_returns_upcoming_events_soonest_first, tests/unit/test_event_service_read.py::test_list_upcoming_excludes_an_event_starting_right_now
- [x] `GET /api/events/search` searches by name | proof: tests/integration/test_events_search_text.py::test_search_by_name_ignores_case_and_matches_part_of_the_name
- [x] `GET /api/events/search` searches by venue | proof: tests/integration/test_events_search_text.py::test_search_by_venue_ignores_case_and_matches_part_of_the_venue
- [x] `GET /api/events/search` searches by category | proof: tests/integration/test_events_search_text.py::test_search_by_category_returns_only_that_category
- [x] `GET /api/events/search` searches by date range | proof: tests/integration/test_events_search_ranges.py::test_date_range_includes_both_whole_days
- [x] `GET /api/events/search` searches by price range | proof: tests/integration/test_events_search_ranges.py::test_price_range_includes_both_limits
- [x] `PUT /api/events/:id` updates an event, admin only | proof: tests/integration/test_events_update.py::test_admin_updates_an_event, ::test_normal_user_cannot_update_an_event, ::test_update_unknown_event_returns_404
- [x] `DELETE /api/events/:id` deletes an event, admin only | proof: tests/integration/test_events_delete.py::test_admin_deletes_an_event_with_204_and_the_row_is_kept, ::test_normal_user_cannot_delete_an_event

## 4. Bookings endpoints (all protected)

- [x] `POST /api/events/:id/book` books tickets with body `{ "tickets": n }` | proof: tests/integration/test_bookings_create.py::test_booking_returns_201_with_the_booking_record
- [x] Seats available decrease by the number of tickets booked | proof: tests/integration/test_bookings_create.py::test_booking_decreases_seats_available
- [x] `POST /api/events/:id/add-seats` with body `{ "seats": n }`, admin only | proof: tests/integration/test_events_add_seats.py::test_admin_adds_seats, ::test_normal_user_cannot_add_seats
- [x] `GET /api/bookings/me` returns the logged-in user's bookings | proof: tests/integration/test_bookings_mine.py::test_my_bookings_lists_only_my_bookings_newest_first, ::test_my_bookings_include_an_event_summary
- [x] `POST /api/bookings/:id/cancel` cancels a booking, only by the user who made it | proof: tests/integration/test_bookings_cancel.py::test_owner_cancels_and_seats_return, ::test_another_user_gets_403_and_seats_stay

## 5. Event data model

- [x] Unique ID | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field
- [x] Event code | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field
- [x] Name | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field
- [x] Venue | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field
- [x] Category (concert, conference, sports, theatre) | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field
- [x] Date and time | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field
- [x] Ticket price | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field
- [x] Number of seats available | proof: backend/app/db/models.py::Event, tests/integration/test_events_create.py::test_admin_creates_an_event_and_gets_201_with_every_field

## 6. Business rules

### Unique event code
- [x] Two events cannot share an event code | proof: backend/app/db/models.py::Event (unique code), tests/integration/test_event_constraints.py::test_database_rejects_a_duplicate_event_code
- [x] Adding an event with an existing code is rejected with a clear error | proof: tests/integration/test_events_create.py::test_create_event_with_an_existing_code_returns_409
- [x] Updating an event to an existing code is rejected with a clear error | proof: tests/integration/test_events_update.py::test_update_to_a_code_used_by_another_event_returns_409

### Ticket count
- [x] Tickets must be a whole number (decimals rejected) | proof: tests/integration/test_bookings_rejections.py::test_invalid_ticket_counts_return_422_and_keep_seats (2.5, "2", "abc")
- [x] Tickets must be at least 1 (0 and negatives rejected) | proof: tests/integration/test_bookings_rejections.py::test_invalid_ticket_counts_return_422_and_keep_seats (0, -1), tests/unit/test_booking_service_rejections.py::test_rejects_fewer_than_one_ticket
- [x] Tickets must not exceed seats available | proof: tests/integration/test_bookings_rejections.py::test_more_tickets_than_seats_returns_409_and_keeps_seats
- [x] Invalid requests are rejected with a clear error | proof: tests/integration/test_bookings_rejections.py (422 VALIDATION_ERROR naming tickets, 409 INSUFFICIENT_SEATS, sold out message)
- [x] Seats available do not change when a request is invalid | proof: tests/integration/test_bookings_rejections.py::test_invalid_ticket_counts_return_422_and_keep_seats, ::test_more_tickets_than_seats_returns_409_and_keeps_seats

### No past events
- [x] An event whose date and time have passed cannot be booked | proof: tests/integration/test_bookings_atomic.py::test_started_event_returns_400_and_keeps_seats, ::test_event_starting_right_now_cannot_be_booked

### Booking record
- [x] Stores the user | proof: tests/integration/test_bookings_create.py::test_booking_is_stored_for_the_logged_in_user
- [x] Stores the event | proof: tests/integration/test_bookings_create.py::test_booking_is_stored_for_the_logged_in_user
- [x] Stores the number of tickets | proof: tests/integration/test_bookings_create.py::test_booking_is_stored_for_the_logged_in_user
- [x] Stores the total price = ticket price at time of booking x tickets | proof: tests/integration/test_bookings_create.py::test_booking_returns_201_with_the_booking_record, ::test_price_change_after_booking_keeps_the_stored_total
- [x] Stores the date and time of booking | proof: tests/integration/test_bookings_create.py::test_booking_returns_201_with_the_booking_record (booked_at)
- [x] Stores a status: confirmed or cancelled | proof: tests/integration/test_bookings_create.py::test_booking_returns_201_with_the_booking_record, tests/integration/test_bookings_cancel.py::test_owner_cancels_and_seats_return

### Cancellation
- [x] Only the user who made the booking can cancel it | proof: tests/integration/test_bookings_cancel.py::test_another_user_gets_403_and_seats_stay
- [x] Only before the event starts | proof: tests/integration/test_bookings_cancel.py::test_cancelling_after_the_event_started_returns_400
- [x] Cancelling marks the booking as cancelled | proof: tests/integration/test_bookings_cancel.py::test_owner_cancels_and_seats_return
- [x] Cancelling returns its tickets to seats available | proof: tests/integration/test_bookings_cancel.py::test_owner_cancels_and_seats_return
- [x] A booking cannot be cancelled twice | proof: tests/integration/test_bookings_cancel.py::test_cancelling_twice_returns_409_and_seats_come_back_once

### Consistency and integrity (added requirement)
- [x] Booking decrements seats with a conditional UPDATE and rowcount check, in the same transaction as the booking insert | proof: backend/app/events/repository.py::take_seats, backend/app/bookings/service.py::book_tickets, tests/unit/test_booking_service_atomic.py::test_rolls_back_when_the_conditional_seat_update_changes_no_row
- [x] A failure after the seat decrement rolls back: seats and bookings both unchanged (rollback test) | proof: tests/integration/test_bookings_atomic.py::test_failure_after_taking_seats_rolls_back_seats_and_booking
- [x] Deterministic concurrency test: a booking based on a stale read is rejected by the conditional UPDATE and seats never go negative | proof: tests/integration/test_bookings_atomic.py::test_booking_from_a_stale_read_is_rejected_and_seats_never_go_negative
- [x] At most one threaded concurrency test, with separate sessions and SQLite `busy_timeout`, and it is not flaky | proof: tests/integration/test_bookings_atomic.py::test_concurrent_bookings_never_oversell (passed 30 runs in a row), ::test_every_connection_waits_for_locks_with_busy_timeout
- [x] Cancellation flips status with `UPDATE ... WHERE id = ? AND status = 'confirmed'`, checks rowcount and restores seats only if 1 row changed, in one transaction | proof: backend/app/bookings/repository.py::cancel, backend/app/bookings/service.py::cancel_booking, tests/unit/test_booking_service_cancel.py::test_rolls_back_when_the_status_update_changes_no_row
- [x] Cancelling the same booking twice restores seats only once | proof: tests/integration/test_bookings_cancel.py::test_cancelling_twice_returns_409_and_seats_come_back_once, ::test_cancel_from_a_stale_read_returns_the_seats_only_once
- [x] CHECK constraints enforced by the database: `seats_available >= 0`, `ticket_price_cents >= 0`, `tickets >= 1`, `total_price_cents >= 0` | proof: tests/integration/test_event_constraints.py, tests/integration/test_booking_constraints.py
- [x] Foreign keys enforced by the database (bookings to users and events) | proof: tests/integration/test_booking_constraints.py::test_database_rejects_an_unknown_user, ::test_database_rejects_an_unknown_event
- [x] Indexes on `bookings.user_id` and `bookings.event_id` | proof: backend/alembic/versions/0003_create_bookings_table.py (ix_bookings_user_id, ix_bookings_event_id)

### Event deletion (added requirement)
- [x] Deleting an event with confirmed bookings returns 409 with a clear message | proof: tests/integration/test_bookings_cancel.py::test_deleting_an_event_with_confirmed_bookings_returns_409
- [x] Otherwise the event is soft-deleted (`deleted_at`) and its booking history is kept | proof: tests/integration/test_bookings_cancel.py::test_event_with_only_cancelled_bookings_is_archived_and_history_kept, tests/integration/test_events_delete.py::test_admin_deletes_an_event_with_204_and_the_row_is_kept
- [x] Archived events are hidden from list, search and get-by-id | proof: tests/integration/test_events_delete.py::test_deleted_event_is_hidden_from_list_get_and_update, tests/integration/test_events_search_edges.py::test_archived_events_never_appear
- [x] Deletion rule documented in README | proof: README.md, Key design decisions: Soft delete and Owner-only cancellation; API overview DELETE row

### Search semantics (added requirement)
- [x] Name and venue are case-insensitive partial matches | proof: tests/integration/test_events_search_text.py::test_search_by_name_ignores_case_and_matches_part_of_the_name, ::test_search_by_venue_ignores_case_and_matches_part_of_the_venue, ::test_search_treats_percent_and_underscore_as_plain_text
- [x] `date_from` and `date_to` are inclusive, and `date_to` covers the whole day | proof: tests/integration/test_events_search_ranges.py::test_date_range_includes_both_whole_days, ::test_same_date_from_and_date_to_returns_that_day, tests/unit/test_event_search_criteria.py
- [x] `min_price` and `max_price` are inclusive | proof: tests/integration/test_events_search_ranges.py::test_price_range_includes_both_limits, ::test_same_min_and_max_price_returns_that_exact_price
- [x] Tests for each boundary, empty params and invalid ranges | proof: tests/integration/test_events_search_ranges.py (boundaries, test_invalid_ranges_are_rejected_with_422), tests/integration/test_events_search_edges.py::test_empty_params_are_ignored, ::test_no_params_return_all_upcoming_events

### Error responses (added requirement)
- [x] `RequestValidationError` handler returns `{ "error": "VALIDATION_ERROR", "message": ... }` with 422 everywhere | proof: backend/app/api/error_handlers.py::handle_validation_error (registered app-wide in register_error_handlers), tests/integration/test_auth_register.py::test_register_rejects_an_invalid_email_with_422
- [x] Every status code and error code documented in README | proof: README.md, API overview: Errors table (400 to 500, every error code)

## 7. Frontend: technology

- [x] Single-page application (SPA) | proof: frontend/src/app/routes.tsx (React Router data router), frontend/src/App.tsx
- [x] HTML5 (semantic elements) | proof: frontend/src/components/layout/AppShell.tsx (header, nav, main, footer), frontend/src/features/events/EventCard.tsx (article, dl, time), frontend/src/features/events/SearchPanel.tsx (form role=search)
- [x] CSS3 | proof: frontend/src/index.css (ticket notch masks, custom properties, keyframes, prefers-reduced-motion)
- [x] Tailwind | proof: frontend/src/index.css (@theme design tokens), frontend/vite.config.ts
- [x] React | proof: frontend/package.json, frontend/src/main.tsx

## 8. Frontend: functionality

- [x] User registration form | proof: frontend/src/features/auth/RegisterPage.tsx, frontend/src/features/auth/pages.test.tsx
- [x] User login form | proof: frontend/src/features/auth/LoginPage.tsx, frontend/src/features/auth/pages.test.tsx
- [x] Dashboard or homepage showing all upcoming events | proof: frontend/src/features/events/EventsPage.tsx, frontend/src/features/events/EventsPage.test.tsx
- [x] Search events | proof: frontend/src/features/events/SearchPanel.tsx, EventsPage.test.tsx 'puts submitted filters in the URL and searches with prices in cents'
- [x] Filter events | proof: frontend/src/features/events/filters.ts, filters.test.ts, EventsPage.test.tsx 'filters by category straight away'
- [x] "Book" button on each event | proof: frontend/src/features/events/BookAction.tsx, BookingDialog.test.tsx 'opens a dialog with one ticket'
- [x] User chooses how many tickets to book | proof: frontend/src/features/bookings/QuantityStepper.tsx, BookingDialog.test.tsx 'keeps the stepper between 1 and the seats available'
- [x] Book button disabled when the event is sold out | proof: BookingDialog.test.tsx 'disables booking with a visible reason when sold out or started'
- [x] Book button disabled when the event has already started | proof: BookingDialog.test.tsx 'disables booking with a visible reason when sold out or started'
- [x] "My Bookings" page listing the logged-in user's bookings | proof: frontend/src/features/bookings/MyBookingsPage.tsx, MyBookingsPage.test.tsx
- [x] "Cancel" button on bookings that can still be cancelled (and only those) | proof: MyBookingsPage.test.tsx 'splits bookings into upcoming, past and cancelled tabs'
- [x] Admin UI: add event | proof: frontend/src/features/admin/EventFormPage.tsx, admin.test.tsx 'creates an event with the price in cents and the time in UTC'
- [x] Admin UI: update event | proof: frontend/src/features/admin/EventFormPage.tsx, admin.test.tsx 'prefills the edit form and saves changes'
- [x] Admin UI: delete event | proof: frontend/src/features/admin/DeleteEventDialog.tsx, admin.test.tsx 'deletes an event after confirming'
- [x] Admin UI: add seats | proof: frontend/src/features/admin/AddSeatsDialog.tsx, admin.test.tsx 'adds seats from a dialog and updates the table'
- [x] Book and Cancel buttons disabled while the request is in flight (no duplicate submits), with tests | proof: BookingDialog.test.tsx and MyBookingsPage.test.tsx 'sends one ... request for a double click'

## 9. Frontend: routing and session (added requirement)

- [x] Route table implemented as in CLAUDE.md | proof: frontend/src/app/routes.tsx, frontend/src/app/routing.test.tsx
- [x] Guests are redirected to login from protected pages, and returned after login | proof: routing.test.tsx 'sends a guest from /bookings to login and back to /bookings after logging in'
- [x] Non-admins cannot reach admin pages | proof: routing.test.tsx 'shows the 403 page to a normal user on an admin page'
- [x] Logged-in users are redirected away from login and register | proof: routing.test.tsx 'sends a logged in user away from /login to the events page'
- [x] Session restored on page reload via `GET /api/auth/me` | proof: frontend/src/features/auth/AuthProvider.tsx, session.test.tsx 'shows a loading state, then restores the session'
- [x] Auto logout when the token expires | proof: session.test.tsx 'logs out automatically when the token expires during use' and 'when the stored token has already expired'
- [x] Any 401 logs the user out | proof: session.test.tsx 'logs out when any API call returns 401', frontend/src/api/client.test.ts
- [x] Logout clears cached data; cross-tab logout works | proof: session.test.tsx 'logout clears the user from the screen and storage' and 'logs out when another tab logs out'
- [x] Search filters kept in the URL (refresh, share, back/forward work) | proof: EventsPage.test.tsx 'searches with the filters from the URL' and 'restores the previous filters on browser back'
- [x] Refreshing any route works in the deployed app (SPA rewrites) | proof: frontend/vercel.json rewrites; https://encore-olive-omega.vercel.app/admin/events returns 200 on a direct load
- [x] 404 and 403 pages | proof: frontend/src/app/pages/NotFoundPage.tsx, ForbiddenPage.tsx, routing.test.tsx

## 10. Design (graded: creativity, visual appeal, responsiveness, UX)

- [x] Clear, original visual direction (not a default template) | proof: ticket-shaped cards with notches and tear line, category stamps, coral and violet palette: frontend/src/index.css, frontend/src/features/events/EventCard.tsx
- [x] Visually appealing: consistent colours, typography, spacing, icons | proof: frontend/src/index.css @theme tokens (brand, accent, ink, status and category colours, Bricolage Grotesque + Inter, radius and shadows)
- [x] Responsive on phone, tablet, desktop (checked at 375px, 768px, 1280px) | proof: checked in the browser at 375, 768 and 1280: mobile menu and filter slide-over, 1/2/3 column grid, admin table as cards on phones; NavBar.test.tsx, EventsPage.test.tsx 'mobile filter panel'
- [x] Great UX: loading skeletons, empty states, error states with retry | proof: EventsPage.test.tsx, MyBookingsPage.test.tsx and admin.test.tsx loading, empty and 'shows ... retry' tests
- [x] Toasts for success and errors with clear messages | proof: frontend/src/components/ui/ToastProvider.tsx (aria-live), BookingDialog.test.tsx, MyBookingsPage.test.tsx, admin.test.tsx toast assertions
- [x] Confirm dialogs for destructive actions (cancel booking, delete event) | proof: frontend/src/features/bookings/CancelDialog.tsx, frontend/src/features/admin/DeleteEventDialog.tsx, MyBookingsPage.test.tsx and admin.test.tsx
- [x] Inline form validation and server errors shown next to the field | proof: admin.test.tsx 'shows a duplicate code from the server under the code field', pages.test.tsx 'shows a taken email next to the email field', BookingDialog.test.tsx 'validates a typed quantity inline'
- [x] Accessible: keyboard navigation, focus states, labels, contrast | proof: frontend/src/components/ui/Dialog.tsx (focus trap, Escape), BookingTabs arrow keys, skip link, focus-visible rings, labelled fields; colours adjusted to WCAG AA in F6
- [x] Dark mode (extra) | proof: frontend/src/components/theme/ThemeToggle.tsx, ThemeToggle.test.tsx, no-flash script in frontend/index.html

## 11. Process: TDD

- [x] Tests written before implementation | proof: every backend and frontend slice has a `test: ... (red)` commit before its `feat: ... (green)` commit, see `git log --oneline`
- [x] Clear Red-Green-Refactor pattern visible in commit history, especially backend | proof: red/green commit pairs for every slice (for example 8a87ea2 then 9681fbf); small refactors were made inside green commits rather than as separate commits
- [x] High test coverage (backend 90%+) | proof: backend 99%, frontend 96.95%: docs/test-report.md; CI fails under 90% (.github/workflows/ci.yml)
- [x] Meaningful test cases (business rules, edge cases, not just happy paths) | proof: docs/test-report.md 'What the tests prove' tables: stale-read overselling, rollback, double cancel, constraints, timing, expiry, cross-tab logout
- [x] Frontend tests for key flows | proof: 100 Vitest + RTL + MSW tests across frontend/src/app, features/auth, events, bookings, admin

## 12. Process: clean code

- [x] Clean, readable, maintainable code | proof: ruff, ruff format, mypy, oxlint --deny-warnings and tsc all pass in CI
- [x] SOLID principles followed (layered: router, service, repository; dependency inversion) | proof: README.md Key design decisions: Layers; services depend on Protocols wired in backend/app/api/deps.py and are unit tested with fakes in backend/tests/unit/fakes.py
- [x] Clear naming conventions (simple, clear function names) | proof: for example book_tickets, cancel_booking, add_seats, has_started, bookingGroup, formatPrice
- [x] No comments in code (user rule); documentation carried by names, README and OpenAPI | proof: grep for comments and docstrings across backend and frontend source finds none; routes carry OpenAPI summaries and Field descriptions
- [x] Clear folder structure (extra point they flagged) | proof: README.md folder tree: feature folders in backend/app and frontend/src/features

## 13. Process: Git

- [x] Git used throughout | proof: 60+ commits from initial setup to final docs
- [x] Frequent commits | proof: one red and one green commit per slice, see `git log --oneline`
- [x] Clear, descriptive messages that tell the development story | proof: Conventional Commit subjects with (red)/(green) markers, see `git log --oneline`

## 14. AI usage policy

- [ ] Every AI-assisted commit has the co-author trailer after two empty lines | partial: every commit from e26e0c1 onwards has it; the 13 earliest commits (initial setup to 5befbe6) were written by hand without it and history is not rewritten
- [ ] Commit body says how AI was used in that commit
- [x] README has a section titled exactly "My AI Usage" | proof: README.md `## My AI Usage`
- [x] "My AI Usage" lists which AI tools were used | proof: README.md My AI Usage: Tools used
- [x] "My AI Usage" explains how each was used | proof: README.md My AI Usage: Concrete examples
- [x] "My AI Usage" includes a reflection on how AI affected the workflow | proof: README.md My AI Usage: Reflection
- [ ] Ready to discuss AI usage in the interview

## 15. Deliverables

- [x] Public Git repository link, or a Git bundle | proof: https://github.com/vgpatel124/Event-Ticket- (public)
- [x] README: clear explanation of the project | proof: README.md intro, Status and Live demo
- [x] README: detailed local setup and run instructions for the backend | proof: README.md Local setup: Backend, environment variables, test accounts
- [x] README: detailed local setup and run instructions for the frontend | proof: README.md Local setup: Frontend
- [x] README: screenshots of the final app in action | proof: README.md Screenshots, docs/screenshots/
- [x] README: the mandatory "My AI Usage" section | proof: README.md My AI Usage
- [x] README: test report showing the results of the test suite | proof: README.md Test report, docs/test-report.md
- [x] README: note that the JWT is kept in `localStorage` for this assignment and HttpOnly cookies would be the production choice | proof: README.md Key design decisions: Session
- [ ] `prompts/` folder at repo root with AI chat history exactly as exported (.md, .json, .jsonl or .txt) or public share links
- [ ] `prompts/` includes every session used on the assessment (including the planning chat)
- [ ] `prompts/` not summarised, edited or converted; only credentials, personal info and local file paths redacted
- [ ] If a tool cannot export, a complete pasted copy of each conversation, with the tool named
- [x] Live deployed app link (optional, brownie points) | proof: https://encore-olive-omega.vercel.app (API https://encore-api-xi.vercel.app), README Live demo

## 16. Extras they flagged as standing out

- [x] Live deployment | proof: both Vercel projects live, Neon Postgres migrated and seeded; steps in docs/DEPLOYMENT.md
- [x] CI/CD pipeline (GitHub Actions: lint, type check, tests, coverage, build, deploy) | proof: .github/workflows/ci.yml; Vercel promotes only after CI and migrations pass, verified with promoted commits (671b018, 1ca3590) and a held-back failing commit (8c5e298), see docs/DEPLOYMENT.md Test results
- [x] Clear folder structure | proof: README.md folder tree
- [x] Well-organised, clean code | proof: CI lint and type checks, layered backend, feature folders on the frontend
- [x] SOLID principles | proof: README.md Key design decisions: Layers, backend/app/api/deps.py

## 17. Submission rules

- [ ] Fresh repository; first commit dated after the assessment was received
- [ ] Not reused or adapted from an earlier Incubyte kata (Sweet Shop, Car Dealership, etc.)
- [ ] No code copied from other repositories or developers
- [ ] All work committed before submitting
- [ ] If using a bundle: `git bundle create shail-patel.bundle --all`, then `git bundle verify shail-patel.bundle` says okay, then upload
