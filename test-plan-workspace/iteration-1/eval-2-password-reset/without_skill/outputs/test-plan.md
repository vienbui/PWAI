# Test Plan: Password Reset Flow

**Document Version:** 1.0
**Date:** 2026-05-18
**Author:** QA Team
**Status:** Draft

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

This test plan covers the end-to-end password reset flow as defined in the requirements document. The following features are in scope:

- **Password Reset Request** (`/forgot-password`): Submitting a reset request via email address, including the response message behavior and email dispatch.
- **Reset Link Validation** (`/reset-password?token=<token>`): Handling valid, expired, already-used, and malformed/missing tokens.
- **New Password Form** (`/reset-password`): Password rules enforcement, field matching, successful reset behavior, and post-reset state (auto-login, redirect, old password invalidation, token invalidation).
- **Rate Limiting**: Per-email and per-IP throttling for reset requests.
- **Non-Functional Security Properties**: Token entropy, hashed token storage, email delivery timing.

### 1.2 Out of Scope

- General authentication flows (login, logout, registration) not directly related to password reset.
- Password reset via SMS or alternative channels (not specified in requirements).
- Account lockout mechanisms outside of reset rate limiting.
- Third-party email service provider internals.
- UI/UX visual design (layout, styling, branding).
- Performance/load testing beyond the specified rate-limit thresholds.

### 1.3 Features Under Test

| Feature | Endpoint / Component |
|---|---|
| Forgot password form | `/forgot-password` |
| Reset email dispatch | Email service / notification system |
| Token validation | `/reset-password?token=<token>` |
| New password form submission | `/reset-password` (POST) |
| Rate limiting (email) | Backend middleware |
| Rate limiting (IP) | Backend middleware |
| Token security (entropy, hashing) | Database / token generation layer |

---

## 2. Risk Analysis

### 2.1 Risk Register

| Risk ID | Risk Description | Likelihood | Impact | Severity | Mitigation |
|---|---|---|---|---|---|
| RISK-001 | Reset tokens exposed in plaintext in DB — enables account takeover | Low | Critical | High | Verify tokens are stored as hashed values; inspect DB schema and token-retrieval logic. |
| RISK-002 | Token entropy insufficient — tokens are guessable via brute force | Low | Critical | High | Validate token generation uses cryptographically random source with >= 128-bit entropy. |
| RISK-003 | Token not invalidated after use — allows replay attacks | Medium | Critical | High | Test that a used token is rejected on second use. |
| RISK-004 | Expired tokens remain valid beyond 60 minutes — bypasses TTL | Medium | High | High | Test boundary conditions at 59 min, 60 min, and 61 min. |
| RISK-005 | Email enumeration via different responses for registered vs. unregistered emails | Medium | Medium | High | Confirm identical response message and timing for both cases. |
| RISK-006 | Rate limiting bypassable (e.g., by rotating IPs or sub-addressing emails) | Medium | High | High | Test edge cases around rate limit counters and reset windows. |
| RISK-007 | Old password still works after successful reset — account integrity violation | Low | Critical | High | Explicitly test old password is rejected post-reset. |
| RISK-008 | User not auto-logged in or not redirected after successful reset | Low | Medium | Medium | Verify session creation and redirect to dashboard on success. |
| RISK-009 | Reset email delivery exceeds 30-second SLA | Medium | Medium | Medium | Measure time from request to email receipt in test environment. |
| RISK-010 | Password rules not enforced server-side (only client-side) | Medium | High | High | Submit invalid passwords directly via API, bypassing the UI. |

### 2.2 Testing Priority

Based on risk severity, the following areas receive highest testing priority:

1. Token security (RISK-001, RISK-002, RISK-003)
2. Token expiry enforcement (RISK-004)
3. Email enumeration prevention (RISK-005)
4. Old password invalidation (RISK-007)
5. Rate limiting (RISK-006)
6. Password rule enforcement (RISK-010)

---

## 3. Test Strategy

### 3.1 Test Levels

| Level | Approach |
|---|---|
| **Unit Testing** | Token generation (entropy validation), password rule validators, rate-limit counter logic. |
| **Integration Testing** | Email dispatch pipeline, token storage and retrieval, session creation on reset success. |
| **System / End-to-End Testing** | Full user flows through the UI and API from reset request to successful login with new password. |
| **Security Testing** | Token replay, brute-force resistance, enumeration checks, direct API manipulation to bypass client-side rules. |
| **Boundary / Negative Testing** | Expiry boundary (59/60/61 minutes), rate-limit threshold (3rd vs. 4th request), password edge cases. |

### 3.2 Test Techniques

- **Equivalence Partitioning**: Valid/invalid token states, valid/invalid passwords, registered/unregistered emails.
- **Boundary Value Analysis**: Token expiry at exactly 60 minutes; rate limits at exactly 3 and 10 requests.
- **Negative Testing**: Malformed tokens, mismatched passwords, passwords that fail each individual rule.
- **Security Probing**: Direct POST requests to API endpoints to bypass UI validation; inspection of database token storage format.

### 3.3 Test Environment Requirements

- Access to a test instance of the application with a reset-able database state.
- Access to a test email inbox (e.g., Mailinator, test SMTP sink) for link retrieval.
- Ability to manipulate system clock or token timestamps to simulate expiry.
- API access (e.g., curl, Postman) to test server-side validation independently of the UI.
- Database read access to verify token hashing.

### 3.4 Test Data Requirements

- At least one registered test user account with a known password.
- At least one unregistered email address.
- Pre-generated tokens in various states: valid, expired, already-used, malformed.

---

## 4. Entry and Exit Criteria

### 4.1 Entry Criteria

- The password reset feature is deployed to the test environment.
- The `/forgot-password` and `/reset-password` endpoints are accessible and returning responses.
- Test email inbox is configured and receiving messages.
- Test database is seeded with at least one registered user account.
- Database read access is available for security assertions.
- Previous blocking defects (if any) have been resolved.

### 4.2 Exit Criteria

- All test scenarios with severity **Critical** or **High** have been executed and passed.
- No open defects of severity Critical remain unresolved.
- High-severity defects have documented workarounds or accepted risk.
- Test coverage of all requirements (REQ-001 through REQ-004 and non-functional requirements) is 100%.
- Traceability matrix is complete with no untested requirements.
- Test results have been reviewed and signed off by the QA lead and product owner.

### 4.3 Suspension Criteria

Testing will be suspended if:
- The password reset endpoint is returning 5xx errors for more than 20% of requests.
- The test email service is unavailable and no alternative is available.
- A Critical security defect is discovered that invalidates subsequent test results (e.g., tokens are exposed in responses).

---

## 5. Test Scenarios

### 5.1 REQ-001: Request Password Reset

---

**TC-001** — Successful reset request with registered email

- **Requirement:** REQ-001
- **Priority:** High
- **Preconditions:** A user account exists with email `user@example.com`.
- **Steps:**
  1. Navigate to `/forgot-password`.
  2. Enter `user@example.com` in the email field.
  3. Submit the form.
- **Expected Result:** Page displays "If that email is registered, you'll receive a link shortly." A password reset email is delivered to `user@example.com` within 30 seconds containing a reset link.

---

**TC-002** — Reset request with unregistered email (email enumeration prevention)

- **Requirement:** REQ-001
- **Priority:** Critical
- **Preconditions:** `unknown@example.com` is not registered in the system.
- **Steps:**
  1. Navigate to `/forgot-password`.
  2. Enter `unknown@example.com`.
  3. Submit the form.
- **Expected Result:** Page displays the same message: "If that email is registered, you'll receive a link shortly." No email is sent. The response time is indistinguishable from TC-001 (no timing difference that could be used for enumeration).

---

**TC-003** — Reset request with empty email field

- **Requirement:** REQ-001
- **Priority:** Medium
- **Preconditions:** None.
- **Steps:**
  1. Navigate to `/forgot-password`.
  2. Leave the email field empty.
  3. Submit the form.
- **Expected Result:** Form validation error is shown (e.g., "Email is required"). No request is sent to the server, or the server returns a 400 error. No reset email is sent.

---

**TC-004** — Reset request with invalid email format

- **Requirement:** REQ-001
- **Priority:** Medium
- **Steps:**
  1. Navigate to `/forgot-password`.
  2. Enter `notanemail` in the email field.
  3. Submit the form.
- **Expected Result:** Validation error indicating an invalid email format. No reset email is sent.

---

**TC-005** — Reset email delivery within 30-second SLA

- **Requirement:** REQ-001, NFR (email timing)
- **Priority:** High
- **Steps:**
  1. Submit a reset request for a registered email.
  2. Note the exact timestamp of submission.
  3. Monitor the test inbox.
- **Expected Result:** The reset email arrives within 30 seconds of the request timestamp.

---

### 5.2 REQ-002: Reset Link Validation

---

**TC-006** — Valid, unexpired token opens new password form

- **Requirement:** REQ-002
- **Priority:** High
- **Preconditions:** A valid reset token has been generated within the last 60 minutes.
- **Steps:**
  1. Click the reset link from the email (e.g., `/reset-password?token=<valid_token>`).
- **Expected Result:** The new password form is displayed.

---

**TC-007** — Expired token (just over 60 minutes) shows expiry error

- **Requirement:** REQ-002
- **Priority:** Critical
- **Preconditions:** A token exists that was created more than 60 minutes ago (e.g., 61 minutes ago, using clock manipulation or a pre-expired token).
- **Steps:**
  1. Navigate to `/reset-password?token=<expired_token>`.
- **Expected Result:** Error message: "This link has expired. Request a new one." The new password form is not displayed.

---

**TC-008** — Token at exactly 60-minute boundary (boundary value)

- **Requirement:** REQ-002
- **Priority:** High
- **Steps:**
  1. Generate a token. Immediately advance system time by exactly 60 minutes (or manipulate the token creation timestamp to be exactly 60 minutes old).
  2. Navigate to `/reset-password?token=<token>`.
- **Expected Result:** Token is treated as expired at or after the 60-minute mark. Document whether the system uses `>60` (exclusive) or `>=60` (inclusive) and verify consistency with requirements.

---

**TC-009** — Token at 59 minutes (just before expiry)

- **Requirement:** REQ-002
- **Priority:** High
- **Steps:**
  1. Generate a token. Advance time to 59 minutes after creation.
  2. Navigate to `/reset-password?token=<token>`.
- **Expected Result:** The new password form is displayed (token is still valid).

---

**TC-010** — Already-used token shows "already used" error

- **Requirement:** REQ-002
- **Priority:** Critical
- **Steps:**
  1. Complete a successful password reset using a valid token.
  2. Navigate to the same reset link again.
- **Expected Result:** Error message: "This link has already been used." The new password form is not displayed.

---

**TC-011** — Malformed token redirects to /forgot-password

- **Requirement:** REQ-002
- **Priority:** High
- **Steps:**
  1. Navigate to `/reset-password?token=thisisnotavalidtoken!!!`.
- **Expected Result:** User is redirected to `/forgot-password`.

---

**TC-012** — Missing token parameter redirects to /forgot-password

- **Requirement:** REQ-002
- **Priority:** High
- **Steps:**
  1. Navigate to `/reset-password` with no `token` query parameter.
- **Expected Result:** User is redirected to `/forgot-password`.

---

**TC-013** — Empty token value redirects to /forgot-password

- **Requirement:** REQ-002
- **Priority:** Medium
- **Steps:**
  1. Navigate to `/reset-password?token=`.
- **Expected Result:** User is redirected to `/forgot-password`.

---

### 5.3 REQ-003: Set New Password

---

**TC-014** — Successful password reset with valid input

- **Requirement:** REQ-003
- **Priority:** Critical
- **Steps:**
  1. Open a valid reset link.
  2. Enter a new password meeting all rules (e.g., `NewPass1!`).
  3. Enter the same value in the Confirm Password field.
  4. Submit the form.
- **Expected Result:** Password is updated. User is automatically logged in. User is redirected to the dashboard.

---

**TC-015** — Old password no longer works after successful reset

- **Requirement:** REQ-003
- **Priority:** Critical
- **Steps:**
  1. Note the current password for the test account.
  2. Complete a successful password reset (TC-014).
  3. Log out.
  4. Attempt to log in using the old password.
- **Expected Result:** Login with old password fails. Login with new password succeeds.

---

**TC-016** — Reset token is invalidated after successful use

- **Requirement:** REQ-003
- **Priority:** Critical
- **Covered by:** TC-010 (re-use of a used token). This scenario specifically confirms it after the password change in TC-014.

---

**TC-017** — Passwords do not match

- **Requirement:** REQ-003
- **Priority:** High
- **Steps:**
  1. Open a valid reset link.
  2. Enter `NewPass1!` in New Password.
  3. Enter `DifferentPass1!` in Confirm Password.
  4. Submit.
- **Expected Result:** Error message indicating passwords do not match. Password is not changed.

---

**TC-018** — Password too short (fewer than 8 characters)

- **Requirement:** REQ-003
- **Priority:** High
- **Steps:**
  1. Open a valid reset link.
  2. Enter `Ab1!` in both password fields.
  3. Submit.
- **Expected Result:** Validation error: password must be at least 8 characters. Password is not changed.

---

**TC-019** — Password missing uppercase letter

- **Requirement:** REQ-003
- **Priority:** High
- **Steps:**
  1. Open a valid reset link.
  2. Enter `newpass1!` (all lowercase, otherwise valid).
  3. Submit.
- **Expected Result:** Validation error indicating an uppercase letter is required. Password is not changed.

---

**TC-020** — Password missing a number

- **Requirement:** REQ-003
- **Priority:** High
- **Steps:**
  1. Open a valid reset link.
  2. Enter `NewPassAA!` (no digit).
  3. Submit.
- **Expected Result:** Validation error indicating a number is required. Password is not changed.

---

**TC-021** — Password missing a special character

- **Requirement:** REQ-003
- **Priority:** High
- **Steps:**
  1. Open a valid reset link.
  2. Enter `NewPass11` (no special character).
  3. Submit.
- **Expected Result:** Validation error indicating a special character is required. Password is not changed.

---

**TC-022** — Password validation enforced server-side (API bypass test)

- **Requirement:** REQ-003
- **Priority:** Critical
- **Steps:**
  1. Obtain a valid reset token.
  2. Send a POST request directly to the reset endpoint with a password that violates all rules (e.g., `abc`), bypassing the UI.
- **Expected Result:** Server returns a 400/422 error. Password is not changed.

---

**TC-023** — Password at exactly 8 characters (boundary)

- **Requirement:** REQ-003
- **Priority:** Medium
- **Steps:**
  1. Open a valid reset link.
  2. Enter `NewPas1!` (exactly 8 characters, meets all rules).
  3. Submit.
- **Expected Result:** Success — password is accepted.

---

**TC-024** — Password at 7 characters (below boundary)

- **Requirement:** REQ-003
- **Priority:** Medium
- **Steps:**
  1. Open a valid reset link.
  2. Enter `NewPa1!` (7 characters).
  3. Submit.
- **Expected Result:** Validation error: password must be at least 8 characters.

---

### 5.4 REQ-004: Rate Limiting

---

**TC-025** — Third reset request within an hour succeeds

- **Requirement:** REQ-004
- **Priority:** High
- **Steps:**
  1. Submit 3 reset requests for the same registered email within one hour.
- **Expected Result:** All 3 requests succeed (display the standard response message; emails are sent for each).

---

**TC-026** — Fourth reset request within an hour is blocked (email rate limit)

- **Requirement:** REQ-004
- **Priority:** Critical
- **Steps:**
  1. Submit 3 reset requests for the same email within one hour.
  2. Submit a 4th request for the same email.
- **Expected Result:** Response shows "Too many attempts. Please try again in 1 hour." No email is sent for the 4th request.

---

**TC-027** — Rate limit resets after one hour (email)

- **Requirement:** REQ-004
- **Priority:** Medium
- **Steps:**
  1. Trigger the email rate limit (4th request blocked).
  2. Advance time by 1 hour (or wait).
  3. Submit another reset request for the same email.
- **Expected Result:** Request is accepted; standard response message is shown; email is sent.

---

**TC-028** — IP-level rate limit: 10th request within an hour succeeds

- **Requirement:** REQ-004
- **Priority:** High
- **Steps:**
  1. Send 10 reset requests from the same IP (using different email addresses to avoid the per-email limit) within one hour.
- **Expected Result:** All 10 requests succeed.

---

**TC-029** — IP-level rate limit: 11th request is blocked

- **Requirement:** REQ-004
- **Priority:** Critical
- **Steps:**
  1. Send 10 reset requests from the same IP within one hour.
  2. Send an 11th request from the same IP.
- **Expected Result:** The 11th request is blocked. Response shows "Too many attempts. Please try again in 1 hour."

---

**TC-030** — IP rate limit is independent of email rate limit

- **Requirement:** REQ-004
- **Priority:** Medium
- **Steps:**
  1. Trigger the per-email limit for `user1@example.com` (4 requests).
  2. Submit a request for `user2@example.com` from the same IP.
- **Expected Result:** The request for `user2@example.com` is processed normally (assuming the IP limit of 10 has not been reached).

---

### 5.5 Non-Functional Security Requirements

---

**TC-031** — Reset tokens are stored as hashed values in the database

- **Requirement:** NFR (token hashing)
- **Priority:** Critical
- **Steps:**
  1. Submit a reset request for a registered email.
  2. Retrieve the token value from the reset email.
  3. Query the database for the reset token record.
- **Expected Result:** The value stored in the database does not match the plaintext token from the email. The stored value is a hash (e.g., SHA-256 or bcrypt) of the token.

---

**TC-032** — Reset tokens have sufficient entropy (>= 128 bits)

- **Requirement:** NFR (token entropy)
- **Priority:** Critical
- **Steps:**
  1. Generate multiple reset tokens (at least 100 via the API or by inspecting token generation code).
  2. Analyze token length and character space.
  3. Review the token generation implementation to confirm use of a cryptographically secure random number generator (CSPRNG).
- **Expected Result:** Each token provides at least 128 bits of entropy. No patterns or collisions are observed. A CSPRNG (e.g., `crypto/rand`, `os.urandom`, `SecureRandom`) is used.

---

## 6. Traceability Matrix

| Requirement | Description | Test Case(s) |
|---|---|---|
| REQ-001 | Reset request via /forgot-password | TC-001, TC-002, TC-003, TC-004, TC-005 |
| REQ-002 | Reset link validation (valid, expired, used, malformed) | TC-006, TC-007, TC-008, TC-009, TC-010, TC-011, TC-012, TC-013 |
| REQ-003 | Set new password (rules, match, success behavior, invalidation) | TC-014, TC-015, TC-016, TC-017, TC-018, TC-019, TC-020, TC-021, TC-022, TC-023, TC-024 |
| REQ-004 | Rate limiting (email: 3/hr; IP: 10/hr) | TC-025, TC-026, TC-027, TC-028, TC-029, TC-030 |
| NFR: Token entropy | Tokens must have >= 128 bits of cryptographic entropy | TC-032 |
| NFR: Token hashing | Tokens stored as hashed values in DB | TC-031 |
| NFR: Email timing | Reset emails delivered within 30 seconds | TC-005 |

### Coverage Summary

| Requirement | Total Test Cases | Critical | High | Medium |
|---|---|---|---|---|
| REQ-001 | 5 | 1 | 2 | 2 |
| REQ-002 | 8 | 2 | 4 | 1 (+ 1 edge) |
| REQ-003 | 11 | 3 | 6 | 2 |
| REQ-004 | 6 | 2 | 2 | 2 |
| NFR | 2 | 2 | 0 | 0 |
| **Total** | **32** | **10** | **14** | **7** |

---

*End of Test Plan*
