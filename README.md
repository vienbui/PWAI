# playwright-ai-qa

**AI-Assisted QA Demo** — EventHub End-to-End Booking Flow

This project demonstrates how a QA engineer can leverage AI (Claude) across every stage of the testing lifecycle, from requirements analysis all the way through automated test execution and reporting.

---

## AI-Assisted QA Workflow

```
Phase 1 ─ Analyze Requirements   →  docs/01-requirements-analysis.md
Phase 2 ─ Create Test Cases       →  docs/02-test-cases.md
Phase 3 ─ Review / Walkthrough    →  (manual review step — use docs as input)
Phase 4 ─ Automate Test Cases     →  tests/event-booking.spec.ts
Phase 5 ─ Generate Report         →  playwright-report/index.html  (after run)
```

---

## What Is Being Tested

> Create a brand-new event from the admin panel, then complete a booking for that event, and finally verify the seat count drops by exactly 1.

**Target application:** `https://eventhub.rahulshettyacademy.com`

### Test flow (8 steps)

| Step | Description                                          |
|------|------------------------------------------------------|
| 1    | Login as authenticated user                          |
| 2    | Create a new event from `/admin/events`              |
| 3    | Navigate to `/events`, find the card, read seat count |
| 4    | Click "Book Now" on the event card                   |
| 5    | Fill and submit the booking form                     |
| 6    | Verify booking confirmation & reference number       |
| 7    | Verify booking appears in "My Bookings"              |
| 8    | Re-read seat count and assert it dropped by exactly 1 |

---

## Project Structure

```
playwright-ai-qa/
├── docs/
│   ├── 01-requirements-analysis.md   ← Phase 1: AI-generated analysis
│   └── 02-test-cases.md              ← Phase 2: Structured test cases
├── helpers/
│   └── auth.ts                       ← Reusable login() + futureDateValue()
├── tests/
│   └── event-booking.spec.ts         ← Phase 4: Automated test (all 8 steps)
├── playwright.config.ts              ← Config: base URL, reporters, timeouts
├── tsconfig.json
├── package.json
└── README.md
```

---

## Setup

**Prerequisites:** Node.js ≥ 18

```bash
# 1. Install dependencies
npm install

# 2. Install Playwright browsers
npx playwright install chromium
```

---

## Running Tests

```bash
# Run all tests (headless, HTML + terminal output)
npm test

# Run with a visible browser window
npm run test:headed

# Run in debug / step-through mode
npm run test:debug
```

---

## Viewing the Report

After a test run, open the HTML report:

```bash
npm run report
```

The report is saved to `playwright-report/index.html`. It includes:
- Pass / fail status per test step
- Screenshots on failure
- Video replay on failure
- Playwright traces for deep debugging

---

## Configuration Highlights (`playwright.config.ts`)

| Setting              | Value                                        |
|----------------------|----------------------------------------------|
| `baseURL`            | `https://eventhub.rahulshettyacademy.com`    |
| `workers`            | `1` (serial — booking test shares state)     |
| `retries`            | `1`                                          |
| `timeout`            | 60 s per test                                |
| `screenshot`         | On failure only                              |
| `video`              | Retained on failure                          |
| `trace`              | Retained on failure                          |
| Reporter             | `list` (terminal) + `html`                   |

---

## Test Credentials

| Field    | Value                      |
|----------|----------------------------|
| Email    | `chloeauto@example.com`    |
| Password | `Test@123`                 |

*These are demo credentials for the public practice application.*

---

## Key Helper Functions (`helpers/auth.ts`)

### `login(page: Page)`
Navigates to `/login`, fills credentials, submits the form, and asserts the "Browse Events" link is visible. Call this at the start of any test that requires an authenticated session.

### `futureDateValue(): string`
Returns a `datetime-local`-compatible string 30 days in the future (e.g. `2026-06-17T10:00`). Used to populate the Event Date & Time field during event creation.

---

## Documentation

| Document                             | Purpose                                             |
|--------------------------------------|-----------------------------------------------------|
| `docs/01-requirements-analysis.md`  | AI-generated scope, risk analysis, traceability     |
| `docs/02-test-cases.md`             | Step-by-step manual test cases (TC-001 automated)   |
