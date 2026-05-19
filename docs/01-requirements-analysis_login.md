# Requirements Analysis
**AI-Assisted QA — Phase 1 of 3**
**Application:** EventHub (`https://eventhub.rahulshettyacademy.com`)
**Feature:** Login Screen
**Analyzed by:** Claude AI (Anthropic) · May 2026

---

## 1. Overview

The Login screen is the entry point for all authenticated users of EventHub. A user must successfully authenticate before accessing the event catalogue or booking features.

| Role  | Entry point | Primary capability                         |
|-------|-------------|--------------------------------------------|
| User  | `/login`    | Authenticate with email + password         |

User journey:

```
Visit /login → Enter credentials → Submit → Land on authenticated home
```

---

## 2. Feature Under Test

### 2.1 Login Form

| Field    | Type / Locator                       | Constraint              |
|----------|--------------------------------------|-------------------------|
| Email    | `getByPlaceholder('you@email.com')`  | Required; valid format  |
| Password | `getByLabel('Password')`             | Required                |
| Submit   | `locator('#login-btn')`              | Submits credentials     |

**Success criterion:** After a valid login, the "Browse Events" navigation link is visible — confirming an authenticated session.

**Failure criterion:** On invalid credentials, an error message is displayed and the user remains on `/login`.

---

## 3. Risk Analysis

| # | Risk                                        | Likelihood | Impact | Mitigation                                                |
|---|---------------------------------------------|------------|--------|-----------------------------------------------------------|
| 1 | Error message text changes between releases | Low        | Medium | Assert visibility of a partial text, not exact string     |
| 2 | Redirect URL differs across environments    | Low        | Low    | Assert "Browse Events" link visibility, not URL           |
| 3 | Password field uses `type="text"` in dev    | Very Low   | Low    | Use `getByLabel` to locate; not sensitive to input type   |
| 4 | Network latency delays post-login redirect  | Medium     | Medium | Rely on `actionTimeout: 15 s` from Playwright config      |

---

## 4. Test Objectives

1. **Authentication** — Valid credentials grant access; invalid credentials are rejected.
2. **Field validation** — Empty required fields prevent form submission.
3. **UX correctness** — Appropriate feedback shown for every outcome (success / failure).

---

## 5. Scope & Out of Scope

### In Scope
- Happy path login with valid credentials.
- Negative: wrong password with valid email.
- Negative: empty email field.
- Negative: empty password field.

### Out of Scope
- Password reset / "forgot password" flow.
- Social / OAuth login.
- Session persistence across browser restarts.
- Rate-limiting / account lockout after N failed attempts.

---

## 6. Test Environment

| Item             | Value                                         |
|------------------|-----------------------------------------------|
| Base URL         | `https://eventhub.rahulshettyacademy.com`     |
| Browser          | Chromium (headless)                           |
| Test credentials | `chloeauto@example.com` / `Test@123`          |
| Framework        | Playwright v1.44+ / TypeScript                |

---

## 7. Traceability Matrix

| Requirement                                  | Test Case ID | Automated? |
|----------------------------------------------|--------------|------------|
| Valid login grants access                    | TC-001       | ✅          |
| Invalid password shows error                 | TC-002       | ✅          |
| Empty email prevents submission              | TC-003       | ✅          |
| Empty password prevents submission           | TC-004       | ✅          |

---

*Next phase → [02-test-cases_login.md](./02-test-cases_login.md)*
