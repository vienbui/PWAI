# Test Cases
**AI-Assisted QA — Phase 2 of 5**
**Application:** EventHub · End-to-End Booking Flow
**Authored by:** Claude AI (Anthropic) · May 2026

---

## Legend

| Symbol | Meaning          |
|--------|------------------|
| ✅      | Pass / Done       |
| ❌      | Fail              |
| ⚙️      | Automated        |
| 🔲      | Manual / Pending  |

---

## TC-001 — Create Event, Book Ticket, Verify Seat Reduction

**Priority:** P0 (Critical)
**Type:** End-to-End · Regression
**Automation:** ⚙️ `tests/event-booking.spec.ts`

### Pre-conditions
- User account `chloeauto@example.com` exists with password `Test@123`.
- The account has admin privileges (can access `/admin/events`).
- Application is accessible at `https://eventhub.rahulshettyacademy.com`.

---

### Step-by-Step

#### Phase A — Login

| Step | Action                                                                          | Expected Result                                        |
|------|---------------------------------------------------------------------------------|--------------------------------------------------------|
| A1   | Navigate to `/login`                                                           | Login page loads with email & password fields          |
| A2   | Fill email field (placeholder `you@email.com`) with `chloeauto@example.com`    | Email field populated                                  |
| A3   | Fill password field (label "Password") with `Test@123`                          | Password field populated (masked)                      |
| A4   | Click `#login-btn`                                                              | Page redirects / updates                               |
| A5   | Assert: link "Browse Events" is visible                                         | **"Browse Events" link visible** — confirms auth ✅     |

---

#### Phase B — Create New Event

| Step | Action                                                                                        | Expected Result                                            |
|------|-----------------------------------------------------------------------------------------------|------------------------------------------------------------|
| B1   | Navigate to `/admin/events`                                                                   | Admin event management page loads                          |
| B2   | Generate unique title: `Test Event ${Date.now()}` — store as `eventTitle`                    | Variable stored for later use                              |
| B3   | Fill `#event-title-input` with `eventTitle`                                                   | Title field populated                                      |
| B4   | Fill `#admin-event-form textarea` with any description                                        | Description field populated                                |
| B5   | Fill label "City" with e.g. "San Francisco"                                                   | City field populated                                       |
| B6   | Fill label "Venue" with e.g. "AI Conference Center"                                           | Venue field populated                                      |
| B7   | Fill label "Event Date & Time" with `futureDateValue()` output (30 days from now, 10:00 AM)   | Date/time field populated with future value                |
| B8   | Fill label "Price ($)" with `100`                                                             | Price field populated                                      |
| B9   | Fill label "Total Seats" with `50`                                                            | Total seats field populated                                |
| B10  | Click `#add-event-btn`                                                                        | Form submits                                               |
| B11  | Assert: toast text "Event created!" is visible                                                | **Toast "Event created!" visible** ✅                       |

---

#### Phase C — Locate Event Card & Capture Seat Count

| Step | Action                                                                                   | Expected Result                                       |
|------|------------------------------------------------------------------------------------------|-------------------------------------------------------|
| C1   | Navigate to `/events`                                                                    | Events catalogue page loads                           |
| C2   | Locate all cards via `data-testid="event-card"`                                          | Card locator created                                  |
| C3   | Assert: `allCards.first()` is visible (page load confirmation)                           | **At least one card visible** ✅                        |
| C4   | Filter cards using `hasText: eventTitle`                                                 | Event card for created event isolated                 |
| C5   | Assert: filtered card is visible (timeout 5 s)                                           | **New event card is visible** ✅                        |
| C6   | Read inner text of element containing "seat"; extract integer with `/\d+/`               | Seat count parsed as integer; stored as `seatsBeforeBooking` |

---

#### Phase D — Book the Event

| Step | Action                                                           | Expected Result                    |
|------|------------------------------------------------------------------|------------------------------------|
| D1   | On the event card, click `data-testid="book-now-btn"`            | Booking form opens                 |
| D2   | Assert: `#ticket-count` has text `1`                             | **Default quantity is 1** ✅        |
| D3   | Fill label "Full Name" with `Chloe Auto`                         | Name field populated               |
| D4   | Fill `#customer-email` with `chloeauto@example.com`              | Email field populated              |
| D5   | Fill placeholder `+91 98765 43210` with `+14155550101`           | Phone field populated              |
| D6   | Click `.confirm-booking-btn`                                     | Form submits                       |

---

#### Phase E — Verify Booking Confirmation

| Step | Action                                                                              | Expected Result                                   |
|------|-------------------------------------------------------------------------------------|---------------------------------------------------|
| E1   | Locate `.booking-ref` (first occurrence)                                            | Booking reference element found                   |
| E2   | Assert: `.booking-ref` is visible                                                   | **Booking reference element visible** ✅            |
| E3   | Read inner text, trim whitespace — store as `bookingRef`                            | `bookingRef` variable populated                   |

---

#### Phase F — Verify "My Bookings"

| Step | Action                                                                                            | Expected Result                                         |
|------|---------------------------------------------------------------------------------------------------|---------------------------------------------------------|
| F1   | Click link "View My Bookings"                                                                     | Navigation triggered                                    |
| F2   | Assert: URL equals `{BASE_URL}/bookings`                                                          | **URL is `/bookings`** ✅                                |
| F3   | Locate all `#booking-card` elements                                                               | Booking cards located                                   |
| F4   | Assert: first booking card is visible                                                             | **At least one booking card visible** ✅                 |
| F5   | Filter booking cards: find one containing `.booking-ref` matching `bookingRef`                    | Matched card isolated                                   |
| F6   | Assert: matched booking card is visible                                                           | **Our booking card is visible** ✅                       |
| F7   | Assert: matched booking card contains `eventTitle`                                                | **Event title shown in booking card** ✅                 |

---

#### Phase G — Verify Seat Reduction

| Step | Action                                                                          | Expected Result                                          |
|------|---------------------------------------------------------------------------------|----------------------------------------------------------|
| G1   | Navigate back to `/events`                                                      | Events catalogue page loads                              |
| G2   | Assert: `allCardsAfter.first()` is visible                                      | **Page loaded with at least one card** ✅                 |
| G3   | Filter cards using `hasText: eventTitle`                                        | Event card found                                         |
| G4   | Assert: card is visible                                                         | **Event card visible** ✅                                 |
| G5   | Read seat count text again; extract integer — store as `seatsAfterBooking`      | Seat count parsed                                        |
| G6   | Assert: `seatsAfterBooking === seatsBeforeBooking - 1`                          | **Seat count decreased by exactly 1** ✅                  |

---

### Post-conditions
- A new event exists in the system.
- One booking record exists linked to that event.
- Seat inventory for the event is reduced by 1.

---

## TC-002 — Login with Invalid Credentials (Negative)
**Priority:** P1 · **Type:** Negative · **Automation:** 🔲 (out of scope for this demo)

| Step | Action                                                     | Expected Result                                    |
|------|------------------------------------------------------------|----------------------------------------------------|
| 1    | Navigate to `/login`                                       | Login page loads                                   |
| 2    | Enter invalid email / wrong password                       | Fields populated                                   |
| 3    | Click `#login-btn`                                         | Form submits                                       |
| 4    | Assert: error message visible; "Browse Events" NOT visible | Login rejected; user stays on login page ✅         |

---

## TC-003 — Seat Count Does Not Change Without Booking (Smoke)
**Priority:** P2 · **Type:** Smoke · **Automation:** 🔲 (out of scope for this demo)

| Step | Action                              | Expected Result                       |
|------|-------------------------------------|---------------------------------------|
| 1    | Navigate to `/events`              | Cards visible                         |
| 2    | Read seat count for any event       | Integer value captured                |
| 3    | Reload page                         | Page reloads                          |
| 4    | Read seat count again               | Value unchanged                       |

---

*← [01-requirements-analysis.md](./01-requirements-analysis.md) · Next phase → Automation: `tests/event-booking.spec.ts`*
