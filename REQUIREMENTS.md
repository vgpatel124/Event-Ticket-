# REQUIREMENTS.md: Assessment Requirement Checklist

Every requirement from "TDD Kata: Event Ticket Booking System" (Incubyte), plus the extra points they flagged. Claude Code ticks an item only when a test or file proves it, and writes that proof (test name or file path) next to it. Intent, partial work or a plan never counts as proof; without proof the item stays unticked.

Format: `- [x] requirement | proof: tests/integration/test_bookings.py::test_rejects_zero_tickets`

---

## 1. Backend: technology and database

- [x] Backend built with Python + FastAPI (one of the allowed stacks) | proof: backend/app/main.py::create_app, tests/integration/test_health.py::test_health_endpoint_reports_ok
- [x] Connects to a real database (SQLite file). App does not use an in-memory database | proof: backend/app/core/config.py (database_url defaults to sqlite:///./event_booking.db), backend/.env.example, tests/integration/test_database.py::test_every_connection_enforces_foreign_keys
- [ ] RESTful API design (resource URLs, correct HTTP methods and status codes)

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

- [ ] `POST /api/events/:id/book` books tickets with body `{ "tickets": n }`
- [ ] Seats available decrease by the number of tickets booked
- [ ] `POST /api/events/:id/add-seats` with body `{ "seats": n }`, admin only
- [ ] `GET /api/bookings/me` returns the logged-in user's bookings
- [ ] `POST /api/bookings/:id/cancel` cancels a booking, only by the user who made it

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
- [ ] Tickets must be a whole number (decimals rejected)
- [ ] Tickets must be at least 1 (0 and negatives rejected)
- [ ] Tickets must not exceed seats available
- [ ] Invalid requests are rejected with a clear error
- [ ] Seats available do not change when a request is invalid

### No past events
- [ ] An event whose date and time have passed cannot be booked

### Booking record
- [ ] Stores the user
- [ ] Stores the event
- [ ] Stores the number of tickets
- [ ] Stores the total price = ticket price at time of booking x tickets
- [ ] Stores the date and time of booking
- [ ] Stores a status: confirmed or cancelled

### Cancellation
- [ ] Only the user who made the booking can cancel it
- [ ] Only before the event starts
- [ ] Cancelling marks the booking as cancelled
- [ ] Cancelling returns its tickets to seats available
- [ ] A booking cannot be cancelled twice

### Consistency and integrity (added requirement)
- [ ] Booking decrements seats with a conditional UPDATE and rowcount check, in the same transaction as the booking insert
- [ ] A failure after the seat decrement rolls back: seats and bookings both unchanged (rollback test)
- [ ] Deterministic concurrency test: a booking based on a stale read is rejected by the conditional UPDATE and seats never go negative
- [ ] At most one threaded concurrency test, with separate sessions and SQLite `busy_timeout`, and it is not flaky
- [ ] Cancellation flips status with `UPDATE ... WHERE id = ? AND status = 'confirmed'`, checks rowcount and restores seats only if 1 row changed, in one transaction
- [ ] Cancelling the same booking twice restores seats only once
- [ ] CHECK constraints enforced by the database: `seats_available >= 0`, `ticket_price_cents >= 0`, `tickets >= 1`, `total_price_cents >= 0`
- [ ] Foreign keys enforced by the database (bookings to users and events)
- [ ] Indexes on `bookings.user_id` and `bookings.event_id`

### Event deletion (added requirement)
- [ ] Deleting an event with confirmed bookings returns 409 with a clear message
- [ ] Otherwise the event is soft-deleted (`deleted_at`) and its booking history is kept
- [x] Archived events are hidden from list, search and get-by-id | proof: tests/integration/test_events_delete.py::test_deleted_event_is_hidden_from_list_get_and_update, tests/integration/test_events_search_edges.py::test_archived_events_never_appear
- [ ] Deletion rule documented in README

### Search semantics (added requirement)
- [x] Name and venue are case-insensitive partial matches | proof: tests/integration/test_events_search_text.py::test_search_by_name_ignores_case_and_matches_part_of_the_name, ::test_search_by_venue_ignores_case_and_matches_part_of_the_venue, ::test_search_treats_percent_and_underscore_as_plain_text
- [x] `date_from` and `date_to` are inclusive, and `date_to` covers the whole day | proof: tests/integration/test_events_search_ranges.py::test_date_range_includes_both_whole_days, ::test_same_date_from_and_date_to_returns_that_day, tests/unit/test_event_search_criteria.py
- [x] `min_price` and `max_price` are inclusive | proof: tests/integration/test_events_search_ranges.py::test_price_range_includes_both_limits, ::test_same_min_and_max_price_returns_that_exact_price
- [x] Tests for each boundary, empty params and invalid ranges | proof: tests/integration/test_events_search_ranges.py (boundaries, test_invalid_ranges_are_rejected_with_422), tests/integration/test_events_search_edges.py::test_empty_params_are_ignored, ::test_no_params_return_all_upcoming_events

### Error responses (added requirement)
- [x] `RequestValidationError` handler returns `{ "error": "VALIDATION_ERROR", "message": ... }` with 422 everywhere | proof: backend/app/api/error_handlers.py::handle_validation_error (registered app-wide in register_error_handlers), tests/integration/test_auth_register.py::test_register_rejects_an_invalid_email_with_422
- [ ] Every status code and error code documented in README

## 7. Frontend: technology

- [ ] Single-page application (SPA)
- [ ] HTML5 (semantic elements)
- [ ] CSS3
- [ ] Tailwind
- [ ] React

## 8. Frontend: functionality

- [ ] User registration form
- [ ] User login form
- [ ] Dashboard or homepage showing all upcoming events
- [ ] Search events
- [ ] Filter events
- [ ] "Book" button on each event
- [ ] User chooses how many tickets to book
- [ ] Book button disabled when the event is sold out
- [ ] Book button disabled when the event has already started
- [ ] "My Bookings" page listing the logged-in user's bookings
- [ ] "Cancel" button on bookings that can still be cancelled (and only those)
- [ ] Admin UI: add event
- [ ] Admin UI: update event
- [ ] Admin UI: delete event
- [ ] Admin UI: add seats
- [ ] Book and Cancel buttons disabled while the request is in flight (no duplicate submits), with tests

## 9. Frontend: routing and session (added requirement)

- [ ] Route table implemented as in CLAUDE.md
- [ ] Guests are redirected to login from protected pages, and returned after login
- [ ] Non-admins cannot reach admin pages
- [ ] Logged-in users are redirected away from login and register
- [ ] Session restored on page reload via `GET /api/auth/me`
- [ ] Auto logout when the token expires
- [ ] Any 401 logs the user out
- [ ] Logout clears cached data; cross-tab logout works
- [ ] Search filters kept in the URL (refresh, share, back/forward work)
- [ ] Refreshing any route works in the deployed app (SPA rewrites)
- [ ] 404 and 403 pages

## 10. Design (graded: creativity, visual appeal, responsiveness, UX)

- [ ] Clear, original visual direction (not a default template)
- [ ] Visually appealing: consistent colours, typography, spacing, icons
- [ ] Responsive on phone, tablet, desktop (checked at 375px, 768px, 1280px)
- [ ] Great UX: loading skeletons, empty states, error states with retry
- [ ] Toasts for success and errors with clear messages
- [ ] Confirm dialogs for destructive actions (cancel booking, delete event)
- [ ] Inline form validation and server errors shown next to the field
- [ ] Accessible: keyboard navigation, focus states, labels, contrast
- [ ] Dark mode (extra)

## 11. Process: TDD

- [ ] Tests written before implementation
- [ ] Clear Red-Green-Refactor pattern visible in commit history, especially backend
- [ ] High test coverage (backend 90%+)
- [ ] Meaningful test cases (business rules, edge cases, not just happy paths)
- [ ] Frontend tests for key flows

## 12. Process: clean code

- [ ] Clean, readable, maintainable code
- [ ] SOLID principles followed (layered: router, service, repository; dependency inversion)
- [ ] Clear naming conventions (simple, clear function names)
- [ ] No comments in code (user rule); documentation carried by names, README and OpenAPI
- [ ] Clear folder structure (extra point they flagged)

## 13. Process: Git

- [ ] Git used throughout
- [ ] Frequent commits
- [ ] Clear, descriptive messages that tell the development story

## 14. AI usage policy

- [ ] Every AI-assisted commit has the co-author trailer after two empty lines
- [ ] Commit body says how AI was used in that commit
- [ ] README has a section titled exactly "My AI Usage"
- [ ] "My AI Usage" lists which AI tools were used
- [ ] "My AI Usage" explains how each was used
- [ ] "My AI Usage" includes a reflection on how AI affected the workflow
- [ ] Ready to discuss AI usage in the interview

## 15. Deliverables

- [ ] Public Git repository link, or a Git bundle
- [ ] README: clear explanation of the project
- [ ] README: detailed local setup and run instructions for the backend
- [ ] README: detailed local setup and run instructions for the frontend
- [ ] README: screenshots of the final app in action
- [ ] README: the mandatory "My AI Usage" section
- [ ] README: test report showing the results of the test suite
- [ ] README: note that the JWT is kept in `localStorage` for this assignment and HttpOnly cookies would be the production choice
- [ ] `prompts/` folder at repo root with AI chat history exactly as exported (.md, .json, .jsonl or .txt) or public share links
- [ ] `prompts/` includes every session used on the assessment (including the planning chat)
- [ ] `prompts/` not summarised, edited or converted; only credentials, personal info and local file paths redacted
- [ ] If a tool cannot export, a complete pasted copy of each conversation, with the tool named
- [ ] Live deployed app link (optional, brownie points)

## 16. Extras they flagged as standing out

- [ ] Live deployment
- [ ] CI/CD pipeline (GitHub Actions: lint, type check, tests, coverage, build, deploy)
- [ ] Clear folder structure
- [ ] Well-organised, clean code
- [ ] SOLID principles

## 17. Submission rules

- [ ] Fresh repository; first commit dated after the assessment was received
- [ ] Not reused or adapted from an earlier Incubyte kata (Sweet Shop, Car Dealership, etc.)
- [ ] No code copied from other repositories or developers
- [ ] All work committed before submitting
- [ ] If using a bundle: `git bundle create shail-patel.bundle --all`, then `git bundle verify shail-patel.bundle` says okay, then upload
