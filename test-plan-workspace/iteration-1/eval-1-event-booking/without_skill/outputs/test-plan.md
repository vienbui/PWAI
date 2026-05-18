# Test Plan: EventHub — Event Booking Module

**Document Version:** 1.0
**Date:** 2026-05-18
**Prepared by:** QA Team
**Project:** EventHub Web Platform

---

## Table of Contents

1. [Scope](#1-scope)
2. [Risk Analysis](#2-risk-analysis)
3. [Test Strategy](#3-test-strategy)
4. [Entry and Exit Criteria](#4-entry-and-exit-criteria)
5. [Test Scenarios](#5-test-scenarios)
6. [Traceability Matrix](#6-traceability-matrix)

---

## 1. Scope

### 1.1 In Scope

The following functional areas are covered by this test plan:

| Area | Requirements |
|------|-------------|
| User Registration | REQ-001 |
| User Login & Account Lockout | REQ-002 |
| Event Creation (Admin) | REQ-003 |
| Event Browsing & Search | REQ-004 |
| Ticket Booking | REQ-005 |
| My Bookings & Cancellation | REQ-006 |
| Seat Inventory Integrity | REQ-007 |
| Non-Functional: Performance | NFR-001, NFR-002 |
| Non-Functional: Security | NFR-003, NFR-004 |

### 1.2 Out of Scope

- Payment gateway integration (not specified in requirements)
- Email delivery infrastructure (confirmation emails tested for trigger, not delivery)
- Mobile native applications
- Admin user management (creating/deleting admin accounts)
- Third-party integrations not mentioned in requirements

### 1.3 Test Environment

- **Application:** EventHub web platform (staging environment)
- **Browsers:** Chrome (latest), Firefox (latest), Safari (latest), Edge (latest)
- **User Roles:** Guest, Registered User, Admin
- **Database:** Staging database with seeded test data
- **Network:** Standard broadband connection for performance benchmarks

---

## 2. Risk Analysis

### 2.1 Risk Register

| Risk ID | Description | Likelihood | Impact | Severity | Mitigation |
|---------|-------------|-----------|--------|----------|-----------|
| RISK-001 | Race condition on last-seat booking leads to overselling | High | Critical | Critical | Prioritize concurrency tests (TC-007-03); test with load simulation tool |
| RISK-002 | Seat count goes negative due to concurrent cancellations and bookings | Medium | Critical | High | Atomic transaction tests; verify DB constraints |
| RISK-003 | Account lockout can be bypassed or causes denial-of-service on legitimate users | Medium | High | High | Test lockout boundary conditions and unlock timing |
| RISK-004 | Password stored in plaintext or with weak hashing | Low | Critical | High | Security audit of registration flow; verify bcrypt cost factor |
| RISK-005 | Past-date events can be created by admin | Medium | Medium | Medium | Validate date/time field boundary testing |
| RISK-006 | Cancellation after the 24-hour window is permitted | Medium | Medium | Medium | Test exact boundary conditions (24h, 24h+1min, 23h59min before event) |
| RISK-007 | Seat count not restored on cancellation | Medium | High | High | Verify seat restoration in cancellation flow |
| RISK-008 | Guest users can access booking endpoints directly via URL | Medium | High | High | Test direct URL access and API endpoint authorization |
| RISK-009 | Page load exceeds 2-second threshold under load | Medium | Medium | Medium | Performance testing with 500 concurrent users |
| RISK-010 | Duplicate email registration succeeds | Low | Medium | Medium | Test unique email constraint at boundary and with case variations |

### 2.2 Risk Priority Summary

- **Critical:** RISK-001, RISK-002 — Address first; block release if failures found
- **High:** RISK-003, RISK-004, RISK-007, RISK-008 — Must pass before release
- **Medium:** RISK-005, RISK-006, RISK-009, RISK-010 — Target for full regression

---

## 3. Test Strategy

### 3.1 Testing Levels

**Functional Testing**
- Black-box testing of all user-facing features against requirements
- Boundary value analysis for numeric inputs (seat quantity, password length, lockout attempts)
- Equivalence partitioning for input fields (valid/invalid email formats, password patterns)
- State transition testing for booking lifecycle (booked → cancelled → seat restored)

**Integration Testing**
- End-to-end booking flow: registration → login → browse → book → view booking → cancel
- Admin flow: login → create event → verify public visibility
- Email trigger verification (confirm emails are dispatched at correct lifecycle points)

**Security Testing**
- Authentication bypass attempts (direct URL access to protected pages)
- Password storage verification (bcrypt, cost factor ≥ 12)
- HTTPS enforcement on all endpoints
- Session handling after account lockout

**Performance Testing**
- Page load time measurement for `/events` and `/bookings` pages
- Concurrent user simulation: 500 simultaneous users browsing events
- Concurrent booking simulation: multiple users booking the last available ticket

**Regression Testing**
- Re-run all critical and high-priority test cases after any code change
- Automated regression suite targeting REQ-001 through REQ-007

### 3.2 Test Design Techniques

| Technique | Applied To |
|-----------|-----------|
| Boundary Value Analysis | Password length, seat quantity, lockout attempt count, cancellation 24h window |
| Equivalence Partitioning | Email formats, phone number formats, price/seat input values |
| State Transition Testing | Booking lifecycle, account lockout/unlock |
| Exploratory Testing | Admin event creation, search functionality |
| Concurrency/Load Testing | Seat inventory integrity under simultaneous requests |

### 3.3 Tools

| Tool | Purpose |
|------|---------|
| Selenium / Playwright | UI functional automation |
| Postman / REST Client | API-level testing |
| JMeter / k6 | Performance and concurrency testing |
| OWASP ZAP | Security scanning |
| Browser DevTools | HTTPS verification, network timing |

---

## 4. Entry and Exit Criteria

### 4.1 Entry Criteria

- [ ] Requirements document reviewed and signed off
- [ ] Test environment provisioned and accessible
- [ ] Staging database populated with required seed data (test users, events)
- [ ] Application build deployed to staging environment
- [ ] All critical defects from previous build resolved
- [ ] Test cases written, reviewed, and approved
- [ ] Test data prepared (valid/invalid user accounts, events at various seat counts)

### 4.2 Exit Criteria

- [ ] All test cases in scope executed at least once
- [ ] 100% of Critical and High severity test cases passed
- [ ] No open Critical or High severity defects
- [ ] Medium severity defect count reviewed and accepted by product owner
- [ ] Concurrency tests for REQ-007 passed with zero overselling
- [ ] Performance benchmarks met: page load < 2s, supports 500 concurrent users
- [ ] Security checks passed: HTTPS enforced, bcrypt verified
- [ ] Test summary report reviewed and signed off

### 4.3 Suspension Criteria

Testing is suspended if:
- A Critical defect blocks more than 30% of test execution
- The staging environment is unavailable for more than 4 hours
- Core authentication (REQ-001, REQ-002) is broken, preventing other tests

---

## 5. Test Scenarios

### REQ-001: User Registration

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-001-01 | Successful registration with valid data | 1. Navigate to registration page. 2. Enter valid full name, unique email, password meeting criteria. 3. Submit form. | Confirmation email triggered; user redirected to dashboard. | High |
| TC-001-02 | Registration with duplicate email | 1. Register using an email already in the system. 2. Submit form. | Inline validation error shown; registration rejected. | High |
| TC-001-03 | Password below minimum length (7 chars) | 1. Enter a 7-character password with no number. 2. Submit. | Inline error: password too short. | High |
| TC-001-04 | Password at minimum length without number (8 chars, no digit) | 1. Enter 8-character password with no digit. 2. Submit. | Inline error: password must contain at least one number. | Medium |
| TC-001-05 | Password at minimum length with number (8 chars, 1 digit) | 1. Enter valid 8-character password containing one number. 2. Submit. | Registration succeeds. | High |
| TC-001-06 | Missing required fields (blank form submission) | 1. Leave all fields blank. 2. Submit. | Inline validation messages shown for each required field. | Medium |
| TC-001-07 | Invalid email format | 1. Enter "notanemail" in email field. 2. Submit. | Inline error: invalid email format. | Medium |
| TC-001-08 | Email uniqueness case sensitivity | 1. Register with "User@example.com". 2. Attempt to register again with "user@example.com". | Second registration rejected as duplicate. | Medium |

---

### REQ-002: User Login

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-002-01 | Successful login with valid credentials | 1. Enter registered email and correct password. 2. Submit. | User redirected to dashboard; "Browse Events" visible in nav. | Critical |
| TC-002-02 | Login with incorrect password | 1. Enter valid email and wrong password. 2. Submit. | Generic error message shown (no indication whether email or password is wrong). | High |
| TC-002-03 | Login with unregistered email | 1. Enter non-existent email and any password. 2. Submit. | Same generic error message as TC-002-02. | High |
| TC-002-04 | Account lockout after 5 failed attempts | 1. Attempt login with wrong password 5 times for the same account. | Account locked for 15 minutes; appropriate message shown. | Critical |
| TC-002-05 | Login attempt on locked account before 15 minutes | 1. Lock account (TC-002-04). 2. Wait 5 minutes. 3. Attempt login with correct credentials. | Login rejected; account still locked. | High |
| TC-002-06 | Login after lockout expires (15+ minutes) | 1. Lock account. 2. Wait 15 minutes. 3. Attempt login with correct credentials. | Login succeeds; user redirected to dashboard. | High |
| TC-002-07 | Lockout counter resets after successful login | 1. Fail login 4 times. 2. Successfully log in. 3. Fail login once more. | Account not locked (counter reset on successful login). | Medium |
| TC-002-08 | Login with empty credentials | 1. Submit login form with blank fields. | Validation messages shown; no generic error from server. | Low |

---

### REQ-003: Event Creation (Admin)

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-003-01 | Admin creates a valid event | 1. Log in as admin. 2. Fill all required fields with valid data (future date). 3. Submit. | Toast "Event created!" shown; event immediately visible on /events. | Critical |
| TC-003-02 | Event creation with a past date | 1. Log in as admin. 2. Set Date & Time to yesterday. 3. Submit. | Validation error: date must be in the future. | High |
| TC-003-03 | Event creation with duplicate title (same admin) | 1. Create an event titled "Spring Gala". 2. Attempt to create another event with the same title under the same admin. | Error: title must be unique per admin account. | High |
| TC-003-04 | Event creation with duplicate title (different admin) | 1. Admin A creates "Spring Gala". 2. Admin B creates "Spring Gala". | Both succeed; title uniqueness is per-admin only. | Medium |
| TC-003-05 | Event creation with missing required fields | 1. Leave one required field blank (e.g., Venue). 2. Submit. | Inline validation error for missing field. | Medium |
| TC-003-06 | New event visible in public catalogue immediately | 1. Admin creates event. 2. Log out. 3. Browse /events as guest. | New event appears in the public event listing. | High |
| TC-003-07 | Event with zero total seats | 1. Admin creates event with Total Seats = 0. 2. Submit. | Validation error or event created and immediately shows "Sold Out". Document expected behavior. | Medium |

---

### REQ-004: Event Browsing

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-004-01 | Published events shown on /events | 1. Navigate to /events as guest. | All published events shown as cards with title, date, city, price, available seats. | Critical |
| TC-004-02 | Search by city | 1. Enter a valid city name in the search field. 2. Submit. | Only events in that city are shown. | High |
| TC-004-03 | Search by keyword in title | 1. Enter a keyword present in an event title. 2. Search. | Matching events returned. | High |
| TC-004-04 | Search by keyword in description | 1. Enter a keyword present only in a description. 2. Search. | Matching events returned. | High |
| TC-004-05 | Search with no matching results | 1. Enter a keyword that matches no events. 2. Search. | Empty result state shown (no events listed). | Medium |
| TC-004-06 | Sold Out badge on events with 0 seats | 1. View an event with 0 available seats. | "Sold Out" badge displayed on the card. | High |
| TC-004-07 | Available seats count is accurate | 1. Note seats shown on a card. 2. Book 2 tickets. 3. Return to /events. | Card now shows (original count − 2) available seats. | High |

---

### REQ-005: Ticket Booking

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-005-01 | Guest attempts to book a ticket | 1. Browse events as guest. 2. Click "Book" on an event. | Redirected to login/registration page; cannot book without account. | Critical |
| TC-005-02 | Registered user books 1 ticket (default) | 1. Log in as registered user. 2. Open an event with available seats. 3. Submit booking form with valid Name, Email, Phone. | Booking reference number displayed; confirmation email triggered; seat count decreases by 1. | Critical |
| TC-005-03 | User books maximum available tickets | 1. Open an event with 3 remaining seats. 2. Set quantity to 3. 3. Submit. | Booking succeeds; event now shows 0 seats and "Sold Out" badge. | High |
| TC-005-04 | User attempts to book more than available seats | 1. Open an event with 2 remaining seats. 2. Attempt to set quantity to 3. | Quantity capped at 2 (max: remaining seats); cannot exceed limit. | High |
| TC-005-05 | Booking form with missing required fields | 1. Leave Phone blank. 2. Submit booking. | Validation error for missing Phone field. | Medium |
| TC-005-06 | Booking reference number is unique | 1. Complete two separate bookings. 2. Compare reference numbers. | Reference numbers are different for each booking. | Medium |
| TC-005-07 | Seat count decreases after successful booking | 1. Note available seats before booking. 2. Book N tickets. 3. Check event card. | Seat count = original − N. | High |

---

### REQ-006: My Bookings & Cancellation

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-006-01 | User views booking history at /bookings | 1. Log in. 2. Navigate to /bookings. | All past and upcoming bookings shown with event title, date, venue, booking reference, ticket quantity. | High |
| TC-006-02 | Cancel a booking more than 24 hours before event | 1. Find a booking for an event > 24 hours away. 2. Click Cancel. | Booking cancelled; seat count restored on the event. | Critical |
| TC-006-03 | Cancel a booking exactly at the 24-hour boundary | 1. Find a booking for an event exactly 24 hours away. 2. Attempt cancellation. | Document expected result (permitted or rejected based on strict/lenient boundary). Confirm consistent behavior. | High |
| TC-006-04 | Cancel a booking less than 24 hours before event | 1. Find a booking for an event < 24 hours away. 2. Attempt cancellation. | Cancellation blocked; appropriate message shown. | Critical |
| TC-006-05 | Seat count restored after cancellation | 1. Note event seat count. 2. Cancel a booking for N tickets. 3. Check event card. | Seat count = pre-cancellation count + N. | Critical |
| TC-006-06 | Cancelled booking no longer appears as upcoming | 1. Cancel a booking. 2. Refresh /bookings. | Cancelled booking no longer listed (or shown with "Cancelled" status). | Medium |
| TC-006-07 | User cannot view another user's bookings | 1. Log in as User A. 2. Attempt to access User B's booking URL directly. | Access denied; only own bookings shown. | High |

---

### REQ-007: Seat Inventory Integrity

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-007-01 | Seat count never goes below 0 | 1. Book all remaining seats on an event. 2. Attempt another booking. | Booking rejected; seat count remains 0, not negative. | Critical |
| TC-007-02 | Concurrent booking of last available seat | 1. Set up an event with 1 remaining seat. 2. Simulate two simultaneous booking requests. | Exactly one booking succeeds; the other receives an error. Seat count = 0. | Critical |
| TC-007-03 | Concurrent booking stress test | 1. Set up an event with 10 seats. 2. Simulate 20 simultaneous booking requests for 1 seat each. | Exactly 10 bookings succeed; 10 fail. Seat count = 0, never negative. | Critical |
| TC-007-04 | Atomic update on cancellation | 1. Simultaneous cancellation and booking for the same event. 2. Observe final seat count. | Seat count is consistent with the net result; no double-count or missed update. | High |

---

### Non-Functional Requirements

| Test ID | Scenario | Steps | Expected Result | Priority |
|---------|----------|-------|-----------------|----------|
| TC-NFR-01 | Page load time for /events | 1. Measure load time for /events page on standard broadband. | Load time < 2 seconds. | High |
| TC-NFR-02 | Page load time for /bookings | 1. Measure load time for /bookings page. | Load time < 2 seconds. | High |
| TC-NFR-03 | Platform supports 500 concurrent users | 1. Use load testing tool to simulate 500 concurrent users browsing /events. | No errors, no significant degradation in response time. | High |
| TC-NFR-04 | Passwords stored with bcrypt | 1. Register a new user. 2. Inspect stored password hash in database. | Hash starts with bcrypt prefix ($2b$); cost factor ≥ 12. | Critical |
| TC-NFR-05 | HTTPS enforced site-wide | 1. Attempt to access HTTP version of each page. | All HTTP requests redirect to HTTPS (301/302). No page served over plain HTTP. | Critical |

---

## 6. Traceability Matrix

| Requirement | Description | Test Case IDs | Coverage |
|-------------|-------------|---------------|----------|
| REQ-001 | User Registration | TC-001-01, TC-001-02, TC-001-03, TC-001-04, TC-001-05, TC-001-06, TC-001-07, TC-001-08 | Full |
| REQ-002 | User Login | TC-002-01, TC-002-02, TC-002-03, TC-002-04, TC-002-05, TC-002-06, TC-002-07, TC-002-08 | Full |
| REQ-003 | Event Creation (Admin) | TC-003-01, TC-003-02, TC-003-03, TC-003-04, TC-003-05, TC-003-06, TC-003-07 | Full |
| REQ-004 | Event Browsing | TC-004-01, TC-004-02, TC-004-03, TC-004-04, TC-004-05, TC-004-06, TC-004-07 | Full |
| REQ-005 | Ticket Booking | TC-005-01, TC-005-02, TC-005-03, TC-005-04, TC-005-05, TC-005-06, TC-005-07 | Full |
| REQ-006 | My Bookings & Cancellation | TC-006-01, TC-006-02, TC-006-03, TC-006-04, TC-006-05, TC-006-06, TC-006-07 | Full |
| REQ-007 | Seat Inventory Integrity | TC-007-01, TC-007-02, TC-007-03, TC-007-04 | Full |
| NFR-001 | Page load < 2 seconds | TC-NFR-01, TC-NFR-02 | Full |
| NFR-002 | 500 concurrent users | TC-NFR-03 | Full |
| NFR-003 | bcrypt password storage | TC-NFR-04 | Full |
| NFR-004 | HTTPS enforced | TC-NFR-05 | Full |

**Total Requirements:** 11 (7 functional + 4 non-functional)
**Total Test Cases:** 54
**Requirements with 100% coverage:** 11 / 11

---

*End of Test Plan*
