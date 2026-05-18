# Test Plan — EventHub End-to-End Booking Flow

**Application:** EventHub (`https://eventhub.rahulshettyacademy.com`)
**Author:** Claude AI (Anthropic) for Axon QA
**Date / Version:** 2026-05-18 · v1.0
**Audience:** QA engineers, developers, product owners, release managers

---

## 1. Test Plan — EventHub Booking Flow

This test plan covers the end-to-end validation of EventHub's core admin-to-user workflow:
an authenticated admin creates a new event in the admin panel, an authenticated user
completes a single-ticket booking against that event, and the system reflects the
inventory change by reducing the displayed seat count by **exactly 1**. The plan
defines the scope, risks, strategy, entry/exit criteria, detailed scenarios, and a
traceability matrix for a single Playwright (TypeScript) automated regression suite
that runs against the public demo environment.

---

## 2. Scope

### In Scope

- **REQ-001** — Authenticate to EventHub using a reusable `login(page)` helper that:
  - Navigates to `/login`
  - Fills email (`chloeauto@example.com`) and password (`Test@123`)
  - Clicks `#login-btn`
  - Asserts the post-login "Browse Events" link to confirm session establishment
- **REQ-002** — Create a brand-new event via the admin panel (`/admin/events`) with
  a unique title, description, city, venue, future date/time, price, and total seats.
- **REQ-003** — Verify the "Event created!" toast is shown after submission.
- **REQ-004** — Locate the freshly created event card on `/events` (filter by the
  unique title) and read the current seat count → `seatsBeforeBooking`.
- **REQ-005** — Complete a single-ticket booking (Full Name, Email, Phone, default
  Quantity = 1) and submit via `.confirm-booking-btn`.
- **REQ-006** — Verify a booking reference is rendered in `.booking-ref`.
- **REQ-007** — Return to `/events`, re-read the seat count for the same event
  → `seatsAfterBooking`, and assert `seatsAfterBooking === seatsBeforeBooking - 1`.
- **REQ-008** — Reusable `login(page)` helper exposed for reuse across the suite.

### Out of Scope

| Out-of-scope item                          | Reason                                                |
|--------------------------------------------|-------------------------------------------------------|
| Multi-ticket bookings (quantity > 1)        | Requirement explicitly asserts a drop of **1**         |
| Payment gateway / real money flows           | Demo app — not part of the inventory contract          |
| Admin edit / delete event                    | Outside the create-then-book-then-verify scope         |
| Negative login / validation tests            | Not requested; covered in TC-002 (manual) for context  |
| Cross-browser / mobile coverage              | Chromium is sufficient for the demo                    |
| Performance, load, or concurrency tests      | Not requested; demo env is shared and unreliable for it|
| Visual regression / accessibility audits     | Not in this requirement                                |
| API-level seat-count verification            | Requirement is to verify the **displayed** seat count  |

---

## 3. Risk Analysis

| # | Risk                                                                 | Likelihood | Impact | Mitigation                                                                                                |
|---|----------------------------------------------------------------------|------------|--------|-----------------------------------------------------------------------------------------------------------|
| 1 | Event title collision with a pre-existing event                       | Medium     | High   | Generate unique title with `Test Event ${Date.now()}`; filter card by `hasText: eventTitle`                |
| 2 | Demo environment is shared — other clients may book the same event    | Medium     | High   | Use a freshly created event per test; capture `seatsBeforeBooking` immediately before booking              |
| 3 | Seat count display format may vary ("3 seats", "Seats left: 3")        | Medium     | Medium | Extract integer with regex `/\d+/` rather than exact-text match                                            |
| 4 | `datetime-local` input format mismatch causes silent rejection         | Medium     | High   | Provide a `futureDateValue()` helper producing `YYYY-MM-DDTHH:MM`; assert toast appears                    |
| 5 | Toast "Event created!" auto-dismisses before assertion                 | Medium     | High   | Assert immediately after submit; bound assertion to ≤ 5 s timeout                                          |
| 6 | Login redirect timing — assertions fire before page hydrates           | Medium     | Medium | Wait on the post-login signal (`getByRole('link', {name: 'Browse Events'})`) inside `login(page)`          |
| 7 | Booking reference selector matches multiple elements on subsequent runs| Low        | High   | Target `.booking-ref.first()` and trim whitespace                                                          |
| 8 | Public demo credentials may be reset or rate-limited                   | Low        | High   | Re-create the account if needed; keep credentials in a single config constant                              |
| 9 | Network instability skews seat-count read between phases               | Low        | Medium | Wait for `event-card` to be visible after `/events` navigation; run with `workers: 1` for serial execution |
| 10| Vague requirement — "complete a booking" doesn't specify quantity      | High       | Low    | Lock test to default `Quantity = 1` (matches displayed `#ticket-count`); flagged in traceability           |
| 11| Vague requirement — "admin panel" assumes the seeded user is admin     | Medium     | Medium | Pre-condition documents required admin privilege for `chloeauto@example.com`                                |

---

## 4. Test Strategy

### Testing Types

| Type           | Why it applies here                                                                                       |
|----------------|-----------------------------------------------------------------------------------------------------------|
| **Functional** | Core requirement — create event, book it, read seat count, verify decrement.                              |
| **E2E**        | Spans admin → user → inventory; cannot be verified at unit/integration level alone.                       |
| **Regression** | Single seat-count contract that downstream features depend on; should run on every PR touching events.    |
| **Smoke**      | Login + browse events serves as a lightweight smoke gate before the full E2E runs.                        |
| **Boundary**   | Validates the *exact* arithmetic delta (`-1`), not "fewer than before" — a boundary on the delta itself.  |

**Not applied** (and why):
- *Negative*: Not in the requirement; would require separate spec covering invalid input scenarios.
- *Performance / Load*: Demo env is unsuitable; out of scope.
- *Security*: Demo app — no PII or production data flows.

### Priority Order

1. **P0** — TS-001 (full happy-path E2E) — the requirement under test.
2. **P1** — TS-002, TS-003 (login helper isolated; toast confirmation isolated) — diagnostics if TS-001 fails.
3. **P2** — TS-004 (seat-count stability without booking) — smoke confirmation that reads don't mutate.

### Environment

| Setting           | Value                                                       |
|-------------------|-------------------------------------------------------------|
| BASE_URL          | `https://eventhub.rahulshettyacademy.com`                   |
| Browser           | Chromium (headless in CI, headed locally for debugging)     |
| Test credentials  | `chloeauto@example.com` / `Test@123` (create if missing)    |
| Workers           | `workers: 1` — serial to avoid shared-event interference    |
| Retries           | `retries: 1` (CI), `retries: 0` (local)                      |
| Timeout (test)    | 60 s                                                         |
| Timeout (action)  | 10 s default; explicit `{ timeout: 5000 }` on toast checks  |

### Test Data Strategy

- **No fixtures, no DB seeding** — the test owns all data it creates.
- Generate uniqueness with `Date.now()` suffix on event title.
- Booking customer data is hardcoded (Chloe Auto, `chloeauto@example.com`, `+14155550101`).
- Future event date computed via `futureDateValue(daysAhead = 30, hour = 10)` helper.
- No teardown of created events — demo app accumulates; this is acceptable.

### Tools

| Concern        | Tool                                                |
|----------------|-----------------------------------------------------|
| Test framework | Playwright `^1.44` (TypeScript)                     |
| Runner         | `@playwright/test`                                  |
| Helpers folder | `helpers/login.ts`, `helpers/dates.ts`              |
| Spec location  | `tests/event-booking.spec.ts`                       |
| CI             | GitHub Actions (Playwright HTML report uploaded)    |
| Reporting      | `playwright-report/` (HTML), trace on first retry   |

### Reusable `login(page)` Helper — Contract

```ts
// helpers/login.ts
import { Page, expect } from '@playwright/test';

const BASE_URL = process.env.BASE_URL ?? 'https://eventhub.rahulshettyacademy.com';

export async function login(
  page: Page,
  email = 'chloeauto@example.com',
  password = 'Test@123',
): Promise<void> {
  await page.goto(`${BASE_URL}/login`);
  await page.getByPlaceholder('you@email.com').fill(email);
  await page.getByLabel('Password').fill(password);
  await page.locator('#login-btn').click();
  await expect(page.getByRole('link', { name: 'Browse Events' })).toBeVisible();
}
```

This helper MUST be called at the start of TS-001. It is the contract every
authenticated test in the suite relies on.

---

## 5. Entry & Exit Criteria

### Entry Criteria

- [ ] EventHub is reachable at `https://eventhub.rahulshettyacademy.com` (HTTP 200 on `/login`).
- [ ] Account `chloeauto@example.com` / `Test@123` exists and has admin privilege on `/admin/events`.
- [ ] Repo dependencies installed (`npm ci`) and Playwright browsers downloaded (`npx playwright install chromium`).
- [ ] `tests/event-booking.spec.ts` and `helpers/login.ts` compile cleanly under `tsc --noEmit`.
- [ ] Test plan reviewed and approved by QA lead.

### Exit Criteria

- [ ] TS-001 (P0) passes on Chromium for two consecutive runs.
- [ ] No P0 defects open against the create-book-decrement flow.
- [ ] ≤ 1 P1 defect open, each with a documented workaround.
- [ ] All P0 + P1 scenarios in this plan have executed; pass rate ≥ 95 %.
- [ ] Playwright HTML report attached to the test cycle's sign-off ticket.
- [ ] QA lead sign-off recorded in the release tracker.

---

## 6. Test Scenarios

### Event Booking E2E (TC-001 in `02-test-cases.md`)

| ID     | Scenario                                                                                                                    | Type        | Priority | Expected Result                                                                                       |
|--------|-----------------------------------------------------------------------------------------------------------------------------|-------------|----------|-------------------------------------------------------------------------------------------------------|
| TS-001 | Admin logs in via `login(page)`, creates a new event with a unique title, books one ticket, and verifies seat count drops by 1 | E2E         | P0       | "Event created!" toast visible; booking ref rendered; `seatsAfter === seatsBefore - 1`                |

### Login Helper

| ID     | Scenario                                                                                              | Type        | Priority | Expected Result                                                                  |
|--------|-------------------------------------------------------------------------------------------------------|-------------|----------|----------------------------------------------------------------------------------|
| TS-002 | Call `login(page)` with valid demo credentials                                                        | Functional  | P1       | Page lands on a state where the "Browse Events" link is visible                  |
| TS-003 | Call `login(page)` with wrong password (manual / exploratory)                                          | Negative    | P2       | "Browse Events" not visible; an error indicator is shown (not asserted in P0)    |

### Admin — Create Event

| ID     | Scenario                                                                                              | Type        | Priority | Expected Result                                                                  |
|--------|-------------------------------------------------------------------------------------------------------|-------------|----------|----------------------------------------------------------------------------------|
| TS-004 | Submit the admin event form with all required fields and a future date                                | Functional  | P0       | Toast "Event created!" appears within 5 s                                        |
| TS-005 | Submitted event appears on `/events` filtered by unique title                                          | Integration | P0       | At least one card matches `hasText: eventTitle` and is visible within 5 s        |
| TS-006 | Past date in `Event Date & Time` (exploratory / manual)                                                | Negative    | P3       | App rejects submission or surfaces a validation error (not asserted in P0 spec)  |

### User — Browse & Book

| ID     | Scenario                                                                                              | Type        | Priority | Expected Result                                                                  |
|--------|-------------------------------------------------------------------------------------------------------|-------------|----------|----------------------------------------------------------------------------------|
| TS-007 | Read seat count from the event card before booking                                                    | Functional  | P0       | Integer parsed via `/\d+/` from the seat text; stored as `seatsBeforeBooking`    |
| TS-008 | Click `data-testid="book-now-btn"` and confirm booking form opens                                     | Functional  | P0       | Booking modal/form visible; `#ticket-count` shows `1`                            |
| TS-009 | Fill Full Name / Email / Phone and submit `.confirm-booking-btn`                                       | Functional  | P0       | Form submits; `.booking-ref` (first) becomes visible                             |

### Booking Confirmation & Inventory

| ID     | Scenario                                                                                              | Type        | Priority | Expected Result                                                                  |
|--------|-------------------------------------------------------------------------------------------------------|-------------|----------|----------------------------------------------------------------------------------|
| TS-010 | Booking reference is rendered in `.booking-ref` after submission                                       | Functional  | P0       | Element is visible; inner text is non-empty after trimming                       |
| TS-011 | Re-read seat count from the same event card after booking                                              | Boundary    | P0       | `seatsAfterBooking === seatsBeforeBooking - 1` (exact decrement, not ≤)          |
| TS-012 | Page reload between two reads of seat count without booking (smoke)                                    | Smoke       | P2       | Seat count unchanged                                                             |

---

## 7. Traceability Matrix

| Requirement ID | Description                                                                  | Test Scenario IDs                  | Coverage   |
|----------------|------------------------------------------------------------------------------|------------------------------------|------------|
| REQ-001        | Reusable `login(page)` helper authenticates the test session                  | TS-001, TS-002                     | ✅ Full     |
| REQ-002        | Admin creates a new event with all required fields                            | TS-001, TS-004                     | ✅ Full     |
| REQ-003        | "Event created!" toast confirms the admin action                              | TS-001, TS-004                     | ✅ Full     |
| REQ-004        | Created event surfaces on `/events`; seat count read pre-booking              | TS-001, TS-005, TS-007             | ✅ Full     |
| REQ-005        | User completes a single-ticket booking via the booking form                   | TS-001, TS-008, TS-009             | ✅ Full     |
| REQ-006        | Booking reference is rendered after submission                                | TS-001, TS-010                     | ✅ Full     |
| REQ-007        | Seat count drops by **exactly 1** after the booking                           | TS-001, TS-011                     | ✅ Full     |
| REQ-008        | `login(page)` helper is reusable across tests                                 | TS-002 (isolated unit-style check) | ⚠️ Partial — only one consumer (TS-001) exists today; reuse demonstrated, not stress-tested across many specs |

### Gap notes

- **REQ-008 (Partial)** — The requirement says the helper should be reusable. We have
  one consumer in this plan; we surface this as a partial-coverage flag so that as
  more specs are added (admin-edit, multi-ticket, etc.) the helper is the only
  authenticated entry-point — not duplicated inline login flows.
- **Vague: "complete a booking"** — Quantity is not specified. We lock the test to
  `Quantity = 1` (the form default) so the assertion `seatsAfter === seatsBefore - 1`
  is unambiguous. If product later clarifies "any quantity", TS-011 must be widened.
- **Vague: "the admin panel"** — Assumes the credentialed user has admin rights.
  Treated as a pre-condition; if it ever becomes false, TS-004 will fail at step
  "navigate to `/admin/events`" rather than silently mis-routing.

---

*Related docs: [01-requirements-analysis.md](./01-requirements-analysis.md) · [02-test-cases.md](./02-test-cases.md)*
