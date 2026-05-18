# Test Plan — Password Reset Flow

## 1. Overview

This test plan covers the end-to-end Password Reset Flow for the web application, including the request initiation, email link delivery, token validation, and new password submission. It is intended for the QA team, developers, and stakeholders involved in the feature release. The plan is based on requirements documented in `req-password-reset.md` and applies to the current implementation cycle. Date: 2026-05-18.

---

## 2. Scope

### In Scope

- **REQ-001 — Forgot Password Page (`/forgot-password`)**: Form rendering, email submission, generic response message (anti-enumeration), and rate limiting messaging.
- **REQ-002 — Reset Link Validation (`/reset-password?token=<token>`)**: Valid token flow, expired token handling, already-used token handling, and malformed/missing token handling.
- **REQ-003 — Set New Password Form**: Password complexity validation (min 8 chars, uppercase, number, special character), password match validation, successful reset (auto-login + dashboard redirect), old password invalidation, and token single-use enforcement.
- **REQ-004 — Rate Limiting**: Per-email limit (3 requests/hour), per-IP limit (10 requests/hour), and user-facing error messaging.
- **Non-Functional**: Token entropy validation (≥128 bits), hashed token storage, and email delivery timing (≤30 seconds).

### Out of Scope

- **Third-party email provider internals**: Delivery infrastructure (e.g., SendGrid/SES) is not tested — only that the system triggers the send within the required window.
- **Mobile/native app variants**: These requirements describe a web flow only; native app password reset (if any) is excluded.
- **Account lockout or suspicious-activity flows**: No requirements cover locking accounts after failed reset attempts beyond the rate limit.
- **Password history enforcement**: Requirements do not specify preventing reuse of previous passwords.
- **Accessibility / i18n testing**: Not specified in requirements; excluded from this cycle.
- **Load / performance testing**: Not in scope; rate limiting is covered functionally, not under load.

---

## 3. Risk Analysis

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Token not invalidated after first use — allows reuse of a consumed link | Medium | Critical | Explicitly test TS-016 (used-token replay); review DB update logic on token consumption |
| Email enumeration via response timing — legitimate vs. non-existent emails respond at different speeds | Medium | High | Test that response time is consistent regardless of whether the email is registered (TS-004) |
| Race condition — token used twice in rapid succession before invalidation completes | Low | High | Test concurrent token submission (TS-017); ensure DB update is atomic |
| Expired token edge case at exactly 60 minutes — off-by-one in expiry check | Medium | Medium | Test at 59 min, 60 min, and 61 min (TS-011, TS-012, TS-013) |
| Rate limit counter not reset after 1 hour — users permanently locked out | Low | High | Test that the 4th request succeeds after the 1-hour window resets (TS-027) |
| Token stored in plaintext — breach exposes live reset tokens | Low | Critical | Inspect DB/token store to confirm hashed storage; flag if untestable from UI (NFR-002) |
| Weak token entropy — tokens guessable by enumeration | Low | Critical | Verify token length/format meets ≥128-bit entropy requirement; consider automated entropy analysis (NFR-001) |
| Auto-login after reset fails silently — user redirected to dashboard but session not established | Medium | High | Verify authenticated session cookie/token is set after TS-020 |
| Password reset email takes >30 seconds — poor UX and potential support burden | Low | Medium | Measure delivery time in staging with realistic mail configuration (NFR-003) |
| Ambiguity: No requirement specifies behavior when the email field is empty or malformed on /forgot-password | Medium | Low | Flag as gap; test empty + invalid email formats and align with dev on expected behavior |

---

## 4. Test Strategy

### Testing Types

- **Functional testing**: The core approach. Every acceptance criterion in REQ-001 through REQ-004 maps directly to one or more functional scenarios. This is the primary testing type given the feature is a clearly defined, stateful flow.
- **Negative / error path testing**: Heavily applied — the requirements define more error states (expired token, used token, malformed token, rate limit exceeded, password mismatch, weak password) than success states. Negative coverage is essential.
- **Boundary testing**: Applied to time-based expiry (60-minute boundary), rate limits (3rd vs. 4th email request, 10th vs. 11th IP request), and password length (7-character vs. 8-character passwords).
- **Security-focused testing**: Applied to token enumeration resistance, anti-enumeration response message, token single-use enforcement, token storage validation, and old-password invalidation. This feature is security-critical — failures here directly expose user accounts.
- **Smoke testing**: A minimal set of P0 scenarios (happy path request → email → valid token → successful reset) to verify the build is testable before full regression.
- **Regression testing**: Run the full scenario table on each code change to the auth service to catch regressions in token generation, email dispatch, or session handling.
- **Integration testing**: Covers the boundary between the web application and the email service (delivery timing) and the authentication system (auto-login after reset).

*Note: Performance/load testing and accessibility testing are not included in this cycle (see Out of Scope).*

### Priority of Testing

Security-critical flows (token single-use, old password invalidation, anti-enumeration) and the happy path are tested first (P0). Rate limiting and error states are P1. Boundary edge cases are P2. NFR verification is P2–P3 depending on tooling availability.

### Environment

Tests run in a **staging environment** configured with a real (or realistic stub) email service, a database that mirrors production schema, and clock-manipulation capability (to simulate token expiry without waiting 60 minutes). Do not test rate-limiting scenarios in production.

### Test Data Strategy

- **Registered emails**: Pre-seed at least 3 user accounts with known credentials.
- **Unregistered emails**: Use addresses not in the database to verify anti-enumeration behavior.
- **Tokens**: Generated by the system during test execution; capture from email or DB. For expiry tests, manipulate the DB timestamp or use a time-mock service rather than waiting 60 real minutes.
- **Rate limit state**: Reset per-email and per-IP counters in the DB/cache before each rate-limit test run to ensure isolation.

### Tools

- **Test framework**: Playwright or Cypress for end-to-end UI automation; REST client (Postman / pytest + requests) for API-level token and rate-limit testing.
- **Email capture**: Mailhog or similar local SMTP trap in staging to intercept and parse reset emails without real delivery.
- **DB access**: Direct DB queries (read-only) to verify token hashing and invalidation state.
- **CI integration**: Run smoke suite (P0) on every PR; full regression suite nightly or pre-release.

---

## 5. Entry & Exit Criteria

### Entry Criteria

- The `/forgot-password` and `/reset-password` endpoints are deployed to the staging environment.
- The email service is connected to a testable mail trap (e.g., Mailhog) in staging.
- At least 3 test user accounts are seeded in the staging database with known credentials.
- DB read access is available to verify token storage format.
- Rate-limit counters can be reset between test runs (via API, DB, or cache flush).
- Clock manipulation is available for token expiry boundary tests (or DB timestamp override is possible).
- The build passes all unit tests and has no P0 open defects blocking auth flows.

### Exit Criteria

- All P0 test scenarios pass with no failures.
- No more than 2 open P1 defects, each with a documented workaround or accepted risk.
- Zero open defects related to security-critical scenarios (token reuse, anti-enumeration, old-password invalidation, token hashing).
- All P2 scenarios executed; any failures triaged and assigned.
- Traceability matrix shows ✅ Full coverage for all functional requirements (REQ-001 through REQ-004).
- NFR token entropy and hashing checks completed or explicitly deferred with documented rationale.
- QA sign-off obtained from the QA lead and acknowledged by the feature owner.

---

## 6. Test Scenarios

### REQ-001: Request Password Reset

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-001 | Navigate to `/forgot-password` — page loads with email input and submit button | Smoke | P0 | Page renders correctly with the email form |
| TS-002 | Submit a registered email address | Functional | P0 | Generic success message displayed: "If that email is registered, you'll receive a link shortly." |
| TS-003 | Submit an email address not registered in the system | Functional | P0 | Same generic message displayed as TS-002 — no hint that the email is unregistered |
| TS-004 | Compare response time for registered vs. unregistered email submission | Security | P1 | Response times are statistically indistinguishable (no timing oracle for enumeration) |
| TS-005 | Submit empty email field | Negative | P1 | Form validation error displayed; no request sent to backend |
| TS-006 | Submit a syntactically invalid email (e.g., "notanemail") | Negative | P1 | Client-side or server-side validation error; no reset email sent |
| TS-007 | Verify reset email arrives in mail trap within 30 seconds of submission | Functional / NFR | P1 | Email received within 30-second window |
| TS-008 | Verify reset email contains a link pointing to `/reset-password?token=<token>` | Functional | P0 | Email contains correct, well-formed reset URL |

### REQ-002: Reset Link Validation

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-009 | Click a valid, unexpired reset link | Smoke | P0 | `/reset-password` page loads showing the new password form |
| TS-010 | Navigate to `/reset-password` with a valid token at ~1 minute after issuance | Functional | P0 | New password form displayed |
| TS-011 | Navigate to `/reset-password` with a token at 59 minutes after issuance | Boundary | P2 | New password form displayed (token still valid) |
| TS-012 | Navigate to `/reset-password` with a token at exactly 60 minutes after issuance | Boundary | P2 | Outcome determined by system's expiry logic; document actual behavior; flag if ambiguous |
| TS-013 | Navigate to `/reset-password` with a token at 61 minutes after issuance | Boundary | P1 | Error displayed: "This link has expired. Request a new one." |
| TS-014 | Navigate to `/reset-password` with a token that expired long ago (e.g., 2 hours) | Functional | P1 | Error displayed: "This link has expired. Request a new one." |
| TS-015 | Navigate to `/reset-password` with a token that has already been successfully used | Functional | P0 | Error displayed: "This link has already been used." |
| TS-016 | Attempt to reuse a consumed token immediately after successful reset (replay) | Security | P0 | Error displayed: "This link has already been used." — token is invalidated |
| TS-017 | Submit the same valid token twice concurrently (race condition simulation) | Security | P1 | Only one submission succeeds; second returns "already used" error |
| TS-018 | Navigate to `/reset-password` with a malformed token (random string, wrong length) | Negative | P1 | Redirect to `/forgot-password` |
| TS-019 | Navigate to `/reset-password` with no token parameter (`/reset-password`) | Negative | P1 | Redirect to `/forgot-password` |

### REQ-003: Set New Password

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-020 | Submit valid new password + matching confirm password on a valid token | Smoke | P0 | Password updated; user auto-logged in; redirected to dashboard |
| TS-021 | Verify authenticated session is active after auto-login (check session cookie / auth token) | Security | P0 | Session is fully established; user can access authenticated routes |
| TS-022 | Attempt to log in with the old password after successful reset | Security | P0 | Login fails — old password no longer works |
| TS-023 | Log in with the new password after successful reset | Functional | P0 | Login succeeds |
| TS-024 | Submit password with exactly 8 characters meeting all rules (boundary — minimum valid) | Boundary | P1 | Password accepted |
| TS-025 | Submit password with exactly 7 characters (boundary — one below minimum) | Boundary | P1 | Validation error: password too short |
| TS-026 | Submit password missing an uppercase letter | Negative | P1 | Validation error indicating missing uppercase requirement |
| TS-027 | Submit password missing a number | Negative | P1 | Validation error indicating missing number requirement |
| TS-028 | Submit password missing a special character | Negative | P1 | Validation error indicating missing special character requirement |
| TS-029 | Submit New Password and Confirm Password fields with different values | Negative | P0 | Validation error: "Passwords must match" (or equivalent); form not submitted |
| TS-030 | Submit form with New Password field empty | Negative | P1 | Validation error; form not submitted |
| TS-031 | Submit form with Confirm Password field empty | Negative | P1 | Validation error; form not submitted |

### REQ-004: Rate Limiting

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-032 | Submit 3 reset requests for the same email within 1 hour (all under limit) | Functional | P1 | All 3 succeed; generic success message shown each time |
| TS-033 | Submit a 4th reset request for the same email within 1 hour (exceeds per-email limit) | Functional | P0 | Error: "Too many attempts. Please try again in 1 hour." |
| TS-034 | Submit the 4th reset request for the same email after the 1-hour window resets | Boundary | P1 | Request succeeds; generic success message shown |
| TS-035 | Submit 10 reset requests from the same IP within 1 hour (all under IP limit) | Functional | P2 | All 10 succeed (assuming different emails or mix of registered/unregistered) |
| TS-036 | Submit an 11th reset request from the same IP within 1 hour (exceeds IP limit) | Functional | P1 | Error: "Too many attempts. Please try again in 1 hour." (or equivalent IP-rate-limit message) |
| TS-037 | Submit a reset request from the same IP after the IP-level 1-hour window resets | Boundary | P2 | Request succeeds |
| TS-038 | Verify per-email rate limit does not affect a different email address from the same IP | Functional | P2 | A different email (not rate-limited) can still request a reset from the same IP, up to the IP limit |

### Non-Functional Requirements

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-039 | Inspect token stored in DB after a reset request — verify it is hashed (not plaintext) | Security / NFR | P0 | Token column contains a hash (e.g., bcrypt/SHA-256 digest), not the raw token from the email |
| TS-040 | Measure the bit-length / entropy of generated tokens (sample 20+ tokens) | Security / NFR | P1 | Token values exhibit ≥128 bits of entropy; no predictable pattern |
| TS-041 | Measure time from reset request submission to email receipt in mail trap | NFR | P1 | Email arrives within 30 seconds in staging under normal load |

---

## 7. Traceability Matrix

| Requirement ID / Description | Test Scenario IDs | Coverage |
|------------------------------|-------------------|----------|
| REQ-001: User navigates to /forgot-password and the page loads | TS-001 | ✅ Full |
| REQ-001: User enters registered email and system sends reset link | TS-002, TS-007, TS-008 | ✅ Full |
| REQ-001: Reset link valid for 60 minutes | TS-010, TS-011, TS-012, TS-013, TS-014 | ✅ Full |
| REQ-001: Generic response message prevents email enumeration | TS-002, TS-003, TS-004 | ✅ Full |
| REQ-002: Valid, unexpired token shows new password form | TS-009, TS-010 | ✅ Full |
| REQ-002: Expired token (>60 min) shows expiry error | TS-013, TS-014 | ✅ Full |
| REQ-002: Already-used token shows "already used" error | TS-015, TS-016 | ✅ Full |
| REQ-002: Malformed/missing token redirects to /forgot-password | TS-018, TS-019 | ✅ Full |
| REQ-003: Form requires New Password + Confirm Password | TS-029, TS-030, TS-031 | ✅ Full |
| REQ-003: Password rules (min 8 chars, uppercase, number, special char) | TS-024, TS-025, TS-026, TS-027, TS-028 | ✅ Full |
| REQ-003: Passwords must match | TS-029 | ✅ Full |
| REQ-003: On success — password updated, auto-login, redirect to dashboard | TS-020, TS-021, TS-023 | ✅ Full |
| REQ-003: Old password no longer works after successful reset | TS-022 | ✅ Full |
| REQ-003: Reset token invalidated immediately after use | TS-015, TS-016, TS-017 | ✅ Full |
| REQ-004: Max 3 reset requests per email per hour | TS-032, TS-033, TS-034 | ✅ Full |
| REQ-004: Error message on exceeding per-email limit | TS-033 | ✅ Full |
| REQ-004: IP-level rate limit (max 10 per IP per hour) | TS-035, TS-036, TS-037 | ✅ Full |
| NFR: Tokens cryptographically random (≥128 bits entropy) | TS-040 | ⚠️ Partial — UI-level tests cannot directly measure entropy; requires DB/token inspection tooling. Flag for security engineer to validate during implementation review. |
| NFR: Tokens stored as hashed values (not plaintext) | TS-039 | ⚠️ Partial — Requires direct DB read access in staging. If DB access is unavailable to QA, this must be verified via developer attestation or a code review check. |
| NFR: Reset email delivered within 30 seconds | TS-007, TS-041 | ✅ Full |

### Gaps & Ambiguities

- **60-minute boundary behavior (TS-012)**: The requirement states tokens expire after ">60 min" but does not define behavior at exactly 60 minutes. Recommend clarifying with the development team whether the boundary is exclusive or inclusive.
- **Empty/invalid email on /forgot-password (TS-005, TS-006)**: Requirements do not explicitly specify input validation behavior for the forgot-password form. Tested as an implied requirement; expected behavior should be confirmed with the team.
- **IP rate-limit error message**: REQ-004 specifies the per-email error message but not a distinct per-IP message. TS-036 uses the same message text; confirm whether IP-triggered and email-triggered limits show the same or different copy.
- **Auto-login mechanism**: REQ-003 specifies "user is automatically logged in" but does not specify the session mechanism (cookie, JWT, etc.). TS-021 validates the session is active; implementation details should be confirmed to write a precise assertion.
