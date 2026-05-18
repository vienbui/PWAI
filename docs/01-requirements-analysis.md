# Requirements Analysis
**AI-Assisted QA — Phase 1 of 5**
**Application:** EventHub (`https://eventhub.rahulshettyacademy.com`)
**Analyzed by:** Claude AI (Anthropic) · May 2026

---

## 1. Overview

EventHub is a web-based event management platform with two distinct user roles:

| Role  | Entry point       | Primary capability                          |
|-------|-------------------|---------------------------------------------|
| Admin | `/admin/events`   | Create, edit, and delete events             |
| User  | `/events`         | Browse events, book tickets, view bookings  |

The user journey under test spans **both roles** in a single session:

```
Admin creates event  →  User browses events  →  User books a ticket  →  System reflects seat reduction
```

---

## 2. Feature Under Test

### 2.1 Admin — Event Creation
An authenticated admin can create a new event by providing:

| Field           | Type              | Constraint                              |
|-----------------|-------------------|-----------------------------------------|
| Title           | Text input        | Required; must be unique enough to find |
| Description     | Textarea          | Required                                |
| City            | Text input        | Required                                |
| Venue           | Text input        | Required                                |
| Event Date/Time | datetime-local    | Required; must be in the future         |
| Price ($)       | Numeric input     | Required; ≥ 0                           |
| Total Seats     | Numeric input     | Required; > 0 (drives inventory)        |

**Success criterion:** A toast notification reading "Event created!" appears after submission.

### 2.2 User — Event Browsing & Booking
An authenticated user can:
- Browse the `/events` catalogue.
- Identify a specific event card (`data-testid="event-card"`).
- Read the current available seat count from the card.
- Click **Book Now** (`data-testid="book-now-btn"`) to open the booking form.

### 2.3 Booking Form
The booking form collects:

| Field      | Locator strategy              | Notes               |
|------------|-------------------------------|---------------------|
| Full Name  | Label "Full Name"             | Free text           |
| Email      | `#customer-email`             | Valid email format  |
| Phone      | Placeholder `+91 98765 43210` | Free text           |
| Quantity   | `#ticket-count` (display)     | Default = 1         |

**Success criterion:** A booking reference number is displayed in `.booking-ref` after submission.

### 2.4 Seat Inventory Reduction
After a successful single-ticket booking, the seat count displayed on the event card **must decrease by exactly 1**.

---

## 3. Risk Analysis

| # | Risk                                       | Likelihood | Impact | Mitigation                                                         |
|---|--------------------------------------------|------------|--------|--------------------------------------------------------------------|
| 1 | Event title collision with existing events | Low        | High   | Append `Date.now()` to title for uniqueness                        |
| 2 | Slow page rendering of event cards         | Medium     | Medium | Use `toBeVisible()` with explicit timeout; await first card first  |
| 3 | Toast notification disappears too quickly  | Medium     | High   | Assert immediately after submit; keep assertion timeout ≤ 5 s      |
| 4 | Booking reference selector not stable      | Low        | High   | Target `.booking-ref.first()` to avoid false matches               |
| 5 | Seat count format changes ("X seats left") | Low        | Medium | Use regex `/\d+/` to extract integer robustly                      |
| 6 | datetime-local input format mismatch       | Medium     | High   | Use `futureDateValue()` helper to output `YYYY-MM-DDTHH:MM`        |
| 7 | Session expiry mid-test                    | Low        | High   | Login at test start; run serially (workers: 1)                     |

---

## 4. Test Objectives

1. **Functional correctness** — All form submissions succeed with expected confirmations.
2. **Data integrity** — Seat count reduces by exactly 1 after one booking.
3. **Cross-flow linkage** — Admin-created events appear in the user-facing catalogue.
4. **Booking traceability** — Booking reference is consistent between confirmation and "My Bookings".

---

## 5. Scope & Out-of-Scope

### In Scope
- Admin login and event creation (happy path).
- User browsing, booking (single ticket, happy path).
- Seat count verification (before vs. after).
- "My Bookings" list verification.

### Out of Scope
- Multi-ticket bookings.
- Payment gateway integration.
- Admin event editing / deletion.
- Negative / validation testing (empty fields, invalid dates, overbooking).
- Cross-browser testing (Chromium only for this demo).
- Performance or load testing.

---

## 6. Test Environment

| Item              | Value                                         |
|-------------------|-----------------------------------------------|
| Base URL          | `https://eventhub.rahulshettyacademy.com`     |
| Browser           | Chromium (headless)                           |
| Test credentials  | `chloeauto@example.com` / `Test@123`          |
| Framework         | Playwright v1.44+ / TypeScript                |
| Node.js           | ≥ 18                                          |

---

## 7. Traceability Matrix

| Requirement                        | Test Case ID | Automated? |
|------------------------------------|--------------|------------|
| Admin can create event             | TC-001       | ✅          |
| Created event appears in catalogue | TC-001       | ✅          |
| User can book event                | TC-001       | ✅          |
| Booking ref shown on confirmation  | TC-001       | ✅          |
| Booking visible in "My Bookings"   | TC-001       | ✅          |
| Seat count decreases by 1          | TC-001       | ✅          |

---

*Next phase → [02-test-cases.md](./02-test-cases.md)*
