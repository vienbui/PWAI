# Test Plan — EventHub Event Booking Module

## 1. Overview

This test plan covers the EventHub web platform's Event Booking Module, including user registration, login, event creation (admin), event browsing, ticket booking, booking management, and seat inventory integrity. The plan is intended for QA engineers, developers, and product stakeholders involved in the initial release. It is scoped to the functional and non-functional requirements defined in the EventHub requirements document (version reviewed 2026-05-18). Testing will validate that all user roles — Guest, Registered User, and Admin — interact with the system as specified and that data integrity is maintained under normal and concurrent conditions.

---

## 2. Scope

### In Scope

- **REQ-001 — User Registration**: Form validation (name, email uniqueness, password rules), confirmation email trigger, redirect to dashboard, inline error messages.
- **REQ-002 — User Login**: Email/password authentication, dashboard redirect, generic error message on failure, account lockout after 5 failed attempts.
- **REQ-003 — Event Creation (Admin)**: Required field validation, future-date enforcement, title uniqueness per admin, success toast notification, immediate appearance in public catalogue.
- **REQ-004 — Event Browsing**: Public event catalogue at `/events`, event card display (title, date, city, price, available seats), keyword and city search, "Sold Out" badge for zero-seat events.
- **REQ-005 — Ticket Booking**: Role-based access (registered users only), quantity selector (1 to remaining seats), booking form validation, booking reference number generation, confirmation email, seat count decrement.
- **REQ-006 — My Bookings**: Booking list at `/bookings`, booking card details, cancellation within 24-hour window, seat count restoration on cancellation.
- **REQ-007 — Seat Inventory Integrity**: Seat count floor at 0, atomic updates, concurrent booking race-condition handling.
- **Non-functional**: Page load time < 2 s, 500 concurrent user support, bcrypt password storage (cost ≥ 12), HTTPS enforcement.

### Out of Scope

- **Payment processing**: No payment or refund flows are described in the requirements; these will be addressed in a separate test cycle if a payment integration is added.
- **Mobile / native apps**: Requirements describe a web platform only; native iOS/Android apps are not in scope.
- **Email delivery infrastructure**: Confirmation emails are tested at the trigger level (correct event fires); actual email delivery and rendering across email clients are out of scope.
- **Admin user management** (creating/deleting admin accounts): Not described in requirements.
- **Accessibility (WCAG) testing**: Not addressed in the current requirements.
- **Localisation / internationalisation**: No multi-language or timezone requirements stated.

---

## 3. Risk Analysis

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Race condition on last available seat (REQ-007) — two users booking simultaneously may both succeed or one may receive a misleading error | High | High | Write dedicated concurrency tests; verify database-level atomic locking; simulate concurrent requests with load tooling |
| Account lockout logic (REQ-002) causes legitimate users to be locked out due to clock drift or off-by-one in attempt counter | Medium | High | Test exact boundary (5th attempt, 6th attempt); verify 15-minute unlock; test that counter resets after successful login |
| Seat count inconsistency after cancellation (REQ-006) — restored count may not sync correctly under concurrent cancellations and new bookings | Medium | High | Test cancellation + simultaneous new booking; verify count is accurate in DB and UI |
| Ambiguous requirement — REQ-006 cancellation boundary: "up to 24 hours before" is not clearly defined as ≥24 h or >24 h (inclusive vs. exclusive edge) | Medium | Medium | Flag to product owner; test both at exactly 24 h and at 23 h 59 min; document assumed behaviour |
| Password validation gap — REQ-001 specifies "at least one number" but does not mention special characters, uppercase, or common-password blocklist | Low | Medium | Test with passwords meeting only stated minimum; note gap in traceability matrix |
| Event title uniqueness scoped per admin (REQ-003) — unclear whether two different admins can create events with the same title | Low | Medium | Clarify with product; test with two admin accounts using the same title |
| Confirmation emails (REQ-001, REQ-005) — no requirement for retry on failure or notification to user if email send fails | Medium | Medium | Verify graceful handling if email service is unavailable; flag gap |
| Performance under 500 concurrent users (NFR) — seat inventory endpoints are the most likely bottleneck | Medium | High | Run load test targeting booking and cancellation endpoints; verify < 2 s response times hold |

---

## 4. Test Strategy

### Testing Types

- **Functional testing** — The primary approach. Every REQ-001 through REQ-007 requirement will be exercised against the acceptance criteria. Applied first because the requirements are purely functional.
- **Negative / error path testing** — Critical for REQ-001 (validation), REQ-002 (bad credentials, lockout), REQ-003 (past dates, duplicate titles), REQ-005 (guest booking attempt, over-capacity quantity). The requirements explicitly call out failure states.
- **Boundary value testing** — Applied to REQ-001 (password length = 7 vs. 8 chars), REQ-002 (4th vs. 5th failed attempt, 14:59 vs. 15:00 lockout duration), REQ-005 (quantity = remaining seats vs. remaining seats + 1), REQ-006 (cancellation at exactly 24 h and just inside/outside that window), REQ-007 (seat count at 0).
- **Integration testing** — REQ-005 and REQ-006 both trigger seat count changes that must be reflected on the public catalogue (REQ-004). These cross-module flows require integration-level verification. Confirmation email triggers (REQ-001, REQ-005) also involve an external service.
- **Concurrency / race-condition testing** — Required by REQ-007. Simulate two simultaneous booking requests for the last available ticket to verify exactly one succeeds.
- **Smoke testing** — A lightweight end-to-end pass (register → login → browse → book → view booking → cancel) will be run after every deployment to staging to gate deeper test execution.
- **Security testing (light)** — Verify HTTPS enforcement across all pages, bcrypt storage (by checking DB hash format), and that login error messages do not leak email/password existence.

### Priority of Testing

1. REQ-007 (Seat Inventory Integrity) and REQ-005 (Booking) — highest business risk; data corruption here directly affects revenue and user trust.
2. REQ-002 (Login) and REQ-001 (Registration) — blocking for all other flows.
3. REQ-006 (My Bookings / Cancellation) — high user-facing impact.
4. REQ-003 (Event Creation) and REQ-004 (Event Browsing) — important but lower complexity.
5. Non-functional requirements — tested in a dedicated performance pass after functional sign-off.

### Environment

Tests will run against a staging environment that mirrors production (same database schema, same third-party integrations stubbed or sandbox-mode). A separate test database will be used to avoid polluting production data.

### Test Data Strategy

- Seed the test database with at least: 2 admin accounts, 5 registered user accounts, 10 published events (varying seat counts including 0, 1, and high values), and a set of existing bookings.
- Use unique email addresses per test run (e.g., timestamp-suffixed) to avoid email-uniqueness collisions.
- For concurrency tests, reset seat counts to a controlled value (e.g., 1) immediately before each run.
- Booking reference numbers should be recorded per test for traceability.

### Tools

- Manual exploratory testing for initial functional coverage.
- Automated regression suite (e.g., Playwright or Cypress) for smoke and critical P0/P1 paths.
- k6 or Locust for concurrency and performance tests.
- Database queries (SQL) to verify atomic seat count updates and password hash format.

---

## 5. Entry & Exit Criteria

### Entry Criteria

- All REQ-001 through REQ-007 features are deployed to the staging environment.
- The staging database is seeded with the agreed test data set.
- All P0 known defects from the previous cycle (if any) are resolved or accepted.
- Test accounts (2 admins, 5 registered users, 1 guest/unauthenticated state) are provisioned and verified.
- The smoke test suite passes with 0 failures.
- HTTPS is confirmed active on the staging domain.

### Exit Criteria

- All P0 test scenarios pass with 0 open P0 defects.
- All P1 test scenarios pass or have accepted workarounds documented.
- No open P2 defects that affect core booking or inventory flows.
- Concurrency test for REQ-007 passes: exactly 1 booking succeeds for the last available seat in 10 consecutive runs.
- Performance test confirms page load < 2 s at 500 concurrent users for the `/events` and `/bookings` endpoints.
- Traceability matrix shows ✅ Full coverage for all REQ-001 through REQ-007 requirements (or ⚠️ Partial with documented rationale).
- QA lead sign-off obtained.

---

## 6. Test Scenarios

### REQ-001: User Registration

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-001 | Register with valid full name, unique email, and password "Password1" (8 chars, 1 number) | Functional | P0 | Account created; confirmation email triggered; user redirected to dashboard |
| TS-002 | Register with email already in the system | Negative | P0 | Inline validation error: email already in use; no account created |
| TS-003 | Register with password of 7 characters (no number) | Boundary / Negative | P1 | Inline error: password must be at least 8 characters and include a number |
| TS-004 | Register with password of exactly 8 characters including one number | Boundary | P1 | Account created successfully |
| TS-005 | Register with password of 8 characters but no number | Negative | P1 | Inline error: password must include at least one number |
| TS-006 | Register leaving the full name field blank | Negative | P1 | Inline validation error on full name field; form does not submit |
| TS-007 | Register leaving the email field blank | Negative | P1 | Inline validation error on email field; form does not submit |
| TS-008 | Register with a malformed email address (e.g., "notanemail") | Negative | P1 | Inline validation error: invalid email format |

### REQ-002: User Login

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-009 | Login with valid email and correct password | Functional / Smoke | P0 | Redirected to dashboard; "Browse Events" link visible in nav |
| TS-010 | Login with valid email but wrong password (1st attempt) | Negative | P0 | Generic error message shown; account not locked |
| TS-011 | Login with non-existent email | Negative | P0 | Generic error message that does not reveal whether email exists |
| TS-012 | Login with wrong password — 4th consecutive attempt (not yet locked) | Boundary | P0 | Generic error; account still accessible |
| TS-013 | Login with wrong password — 5th consecutive attempt | Boundary | P0 | Account locked; user informed it is locked for 15 minutes |
| TS-014 | Attempt login on a locked account within the 15-minute window | Negative | P1 | Locked message shown; login not possible |
| TS-015 | Attempt login on a locked account after 15 minutes have elapsed | Boundary | P1 | Login succeeds with correct credentials; lockout counter reset |
| TS-016 | Verify error message wording does not distinguish between wrong email vs. wrong password | Security | P0 | Same generic message shown for both TS-010 and TS-011 |

### REQ-003: Event Creation (Admin)

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-017 | Admin creates event with all required fields valid and a future date | Functional / Smoke | P0 | Toast "Event created!" displayed; event appears immediately on `/events` |
| TS-018 | Admin creates event with a past date/time | Negative | P0 | Validation error: date must be in the future; event not created |
| TS-019 | Admin creates event with a date of exactly now (current timestamp) | Boundary | P1 | Validation error or acceptance — document expected behaviour with product owner |
| TS-020 | Admin creates event with a title already used by the same admin account | Negative | P1 | Error: title must be unique per admin account |
| TS-021 | Two different admin accounts create events with the same title | Integration | P2 | Clarify with product (see Risk Analysis); document and test expected result |
| TS-022 | Admin submits event creation form with Title field blank | Negative | P1 | Inline validation error on Title; form does not submit |
| TS-023 | Admin creates event with Total Seats = 0 | Boundary / Negative | P2 | Validation error or event created with "Sold Out" state — clarify expected behaviour |
| TS-024 | Admin creates event with Price = 0 (free event) | Boundary | P2 | Event created and displayed as free; no booking-payment flow triggered |
| TS-025 | Non-admin registered user attempts to access event creation page | Negative | P0 | Access denied (redirect or 403); event creation form not accessible |

### REQ-004: Event Browsing

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-026 | Guest visits `/events` — published events are visible | Functional / Smoke | P0 | All published event cards shown; each card displays title, date, city, price, available seats |
| TS-027 | Search by city name that matches one or more events | Functional | P1 | Only events in that city are returned |
| TS-028 | Search by keyword present in an event title | Functional | P1 | Matching events returned |
| TS-029 | Search by keyword present only in an event description | Functional | P1 | Matching events returned |
| TS-030 | Search with a keyword that matches no events | Negative | P2 | Empty state message displayed; no cards shown |
| TS-031 | Event with 0 available seats displays "Sold Out" badge | Functional | P0 | "Sold Out" badge visible on card; no booking option shown (if applicable) |
| TS-032 | Newly created admin event appears on `/events` without page refresh (or after normal reload) | Integration | P1 | Event visible in catalogue immediately after admin creation |

### REQ-005: Ticket Booking

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-033 | Registered user books 1 ticket for an available event with all form fields valid | Functional / Smoke | P0 | Booking reference number displayed; confirmation email triggered; seat count on event card decreases by 1 |
| TS-034 | Guest (unauthenticated) attempts to access the booking flow | Negative | P0 | Redirected to login page; booking not processed |
| TS-035 | Registered user books maximum available seats (all remaining seats) | Boundary | P0 | Booking succeeds; event shows "Sold Out" badge |
| TS-036 | Registered user attempts to book more tickets than remaining seats (quantity = remaining + 1) | Boundary / Negative | P0 | Error: quantity exceeds available seats; booking not processed |
| TS-037 | Quantity selector default value is 1 | Functional | P1 | Booking form opens with quantity = 1 pre-selected |
| TS-038 | Booking form submitted with Phone field blank | Negative | P1 | Inline validation error on Phone; booking not submitted |
| TS-039 | Booking form submitted with invalid email format | Negative | P1 | Inline validation error on Email; booking not submitted |
| TS-040 | Seat count on event card reflects the decrease immediately after successful booking | Integration | P0 | Seat count on `/events` card is decremented by booked quantity |
| TS-041 | Booking reference number is unique for each booking | Functional | P1 | Each booking generates a distinct reference number |

### REQ-006: My Bookings

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-042 | Registered user visits `/bookings` and sees all their bookings | Functional / Smoke | P0 | List shows all past and upcoming bookings; each card has event title, date, venue, booking reference, ticket quantity |
| TS-043 | User cancels a booking more than 24 hours before the event | Functional | P0 | Cancellation succeeds; booking removed from list; seat count for event restored |
| TS-044 | User attempts to cancel a booking exactly 24 hours before the event start time | Boundary | P1 | Clarify inclusive/exclusive boundary with product owner; test and document result |
| TS-045 | User attempts to cancel a booking 23 hours 59 minutes before the event | Boundary | P0 | Cancellation blocked; error message shown |
| TS-046 | User cancels a booking and seat count on event card increases by the cancelled ticket quantity | Integration | P0 | Seat count restored correctly on `/events` card |
| TS-047 | User with no bookings visits `/bookings` | Negative | P2 | Empty state message shown; no errors |
| TS-048 | Cancellation of a booking that would restore a "Sold Out" event removes the "Sold Out" badge | Integration | P1 | "Sold Out" badge disappears; correct seat count displayed |

### REQ-007: Seat Inventory Integrity

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-049 | Two concurrent booking requests for the last available seat | Concurrency | P0 | Exactly one booking succeeds; the other receives an "unavailable" error; seat count does not go below 0 |
| TS-050 | Seat count after a series of bookings and cancellations matches expected total | Functional | P0 | Total = initial seats − booked + cancelled; verified in DB and UI |
| TS-051 | Attempt to book when seat count is exactly 0 | Boundary | P0 | Error: no seats available; booking blocked |
| TS-052 | Concurrent cancellation and new booking on same event | Concurrency | P1 | Final seat count is consistent; no negative or inflated values |
| TS-053 | Seat count update is reflected consistently between the event catalogue and the admin view | Integration | P1 | Both surfaces show the same seat count after any booking or cancellation |

### Non-Functional Requirements

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-054 | Load `/events` page under normal conditions | Performance | P1 | Page load < 2 seconds |
| TS-055 | Simulate 500 concurrent users browsing and booking | Performance | P1 | System remains responsive; seat inventory remains consistent; no 5xx errors |
| TS-056 | Verify stored password hash format in database after registration | Security | P0 | Hash starts with `$2b$` (bcrypt); cost factor ≥ 12 |
| TS-057 | Access any page via HTTP (non-HTTPS) | Security | P0 | Redirected to HTTPS; connection not served over plain HTTP |

---

## 7. Traceability Matrix

| Requirement ID / Description | Test Scenario IDs | Coverage |
|------------------------------|-------------------|----------|
| REQ-001: User registration with name, email, password validation; confirmation email; redirect on success; inline errors on failure | TS-001, TS-002, TS-003, TS-004, TS-005, TS-006, TS-007, TS-008 | ✅ Full |
| REQ-002: Login with email/password; dashboard redirect on success; generic error on failure; lockout after 5 attempts for 15 min | TS-009, TS-010, TS-011, TS-012, TS-013, TS-014, TS-015, TS-016 | ✅ Full |
| REQ-003: Admin event creation with required fields; future-date enforcement; unique title per admin; success toast; immediate public visibility | TS-017, TS-018, TS-019, TS-020, TS-021, TS-022, TS-023, TS-024, TS-025 | ✅ Full |
| REQ-004: Public event catalogue at `/events`; card fields; search by city/keyword; "Sold Out" badge | TS-026, TS-027, TS-028, TS-029, TS-030, TS-031, TS-032 | ✅ Full |
| REQ-005: Registered-user-only booking; quantity selector (1 to remaining); form validation; booking reference; confirmation email; seat decrement | TS-033, TS-034, TS-035, TS-036, TS-037, TS-038, TS-039, TS-040, TS-041 | ✅ Full |
| REQ-006: Booking list at `/bookings`; card details; cancellation ≥24 h before event; seat count restoration | TS-042, TS-043, TS-044, TS-045, TS-046, TS-047, TS-048 | ⚠️ Partial — TS-044 outcome depends on clarification of 24 h boundary (inclusive vs. exclusive); test result to be confirmed with product owner |
| REQ-007: Seat count ≥ 0; concurrent booking handled atomically; only one succeeds for last seat | TS-049, TS-050, TS-051, TS-052, TS-053 | ✅ Full |
| NFR: Page load < 2 s | TS-054, TS-055 | ✅ Full |
| NFR: 500 concurrent users supported | TS-055 | ✅ Full |
| NFR: Passwords stored with bcrypt cost ≥ 12 | TS-056 | ✅ Full |
| NFR: HTTPS enforced | TS-057 | ✅ Full |

### Ambiguities & Gaps Flagged

1. **REQ-006 — 24 h cancellation boundary**: The requirement states "up to 24 hours before" but does not clarify whether the boundary is inclusive (≥24 h allowed, <24 h blocked) or exclusive (>24 h allowed, ≤24 h blocked). TS-044 covers the exact boundary; outcome must be confirmed with the product owner before the scenario is marked pass/fail.

2. **REQ-003 — Title uniqueness scope**: The requirement says "unique per admin account" but does not address whether two different admins can share a title. TS-021 covers this case; expected result needs product owner input.

3. **REQ-003 — Event with Total Seats = 0**: No requirement specifies whether this is valid (immediately sold out) or should be rejected. TS-023 tests this boundary; clarification required.

4. **REQ-001 — Password policy completeness**: Only minimum length (8 chars) and "at least one number" are specified. There is no requirement for uppercase, special characters, or a common-password blocklist. Current tests reflect only what is specified; this gap should be reviewed for security compliance.

5. **REQ-001 / REQ-005 — Email send failure handling**: Neither requirement describes what happens if the confirmation email service is unavailable. Tests verify the trigger fires; graceful degradation behaviour is unspecified and not fully tested.
