# Test Cases
**AI-Assisted QA — Phase 2 of 3**
**Application:** EventHub · Login Screen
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

## TC-001 — Successful Login with Valid Credentials

**Priority:** P0 (Critical)
**Type:** End-to-End · Regression
**Automation:** ⚙️ `tests/login.spec.ts`

### Pre-conditions
- User account `chloeauto@example.com` exists with password `Test@123`.
- Application is accessible at `https://eventhub.rahulshettyacademy.com`.

---

### Step-by-Step

#### Phase A — Navigate & Fill Form

| Step | Action                                                            | Expected Result                       |
|------|-------------------------------------------------------------------|---------------------------------------|
| A1   | Navigate to `/login`                                              | Login page loads with email & password fields |
| A2   | Fill email field (placeholder `you@email.com`) with `chloeauto@example.com` | Email field populated          |
| A3   | Fill password field (label "Password") with `Test@123`            | Password field populated (masked)     |
| A4   | Click `#login-btn`                                                | Page redirects / updates              |

#### Phase B — Verify Success

| Step | Action                                             | Expected Result                                      |
|------|----------------------------------------------------|------------------------------------------------------|
| B1   | Assert: link "Browse Events" is visible            | **"Browse Events" link visible** — confirms auth ✅   |
| B2   | Assert: current URL does **not** contain `/login`  | User has left the login page ✅                       |

---

## TC-002 — Login with Wrong Password (Negative)

**Priority:** P1 (High)
**Type:** Negative · Regression
**Automation:** ⚙️ `tests/login.spec.ts`

### Pre-conditions
- Same as TC-001.

---

### Step-by-Step

#### Phase A — Navigate & Fill Form with Bad Credentials

| Step | Action                                                                  | Expected Result                  |
|------|-------------------------------------------------------------------------|----------------------------------|
| A1   | Navigate to `/login`                                                    | Login page loads                 |
| A2   | Fill email field with `chloeauto@example.com`                           | Email field populated            |
| A3   | Fill password field with `wrongpassword`                                | Password field populated         |
| A4   | Click `#login-btn`                                                      | Form submits                     |

#### Phase B — Verify Failure

| Step | Action                                                      | Expected Result                                        |
|------|-------------------------------------------------------------|--------------------------------------------------------|
| B1   | Assert: an error / alert message is visible on the page     | **Error message visible** ✅                            |
| B2   | Assert: "Browse Events" link is **not** visible             | User is **not** authenticated ✅                        |

---

## TC-003 — Login with Empty Email (Negative)

**Priority:** P1 (High)
**Type:** Negative · Regression
**Automation:** ⚙️ `tests/login.spec.ts`

### Step-by-Step

| Step | Action                                               | Expected Result                                          |
|------|------------------------------------------------------|----------------------------------------------------------|
| 1    | Navigate to `/login`                                 | Login page loads                                         |
| 2    | Leave email field empty                              | Email field remains blank                                |
| 3    | Fill password field with `Test@123`                  | Password field populated                                 |
| 4    | Click `#login-btn`                                   | Form does not navigate away                              |
| 5    | Assert: email field has `required` validation error OR error message visible | Submission blocked ✅ |

---

## TC-004 — Login with Empty Password (Negative)

**Priority:** P1 (High)
**Type:** Negative · Regression
**Automation:** ⚙️ `tests/login.spec.ts`

### Step-by-Step

| Step | Action                                               | Expected Result                                          |
|------|------------------------------------------------------|----------------------------------------------------------|
| 1    | Navigate to `/login`                                 | Login page loads                                         |
| 2    | Fill email field with `chloeauto@example.com`        | Email field populated                                    |
| 3    | Leave password field empty                           | Password field remains blank                             |
| 4    | Click `#login-btn`                                   | Form does not navigate away                              |
| 5    | Assert: password field has `required` validation error OR error message visible | Submission blocked ✅ |

---

*← [01-requirements-analysis_login.md](./01-requirements-analysis_login.md) · Next phase → Automation: `tests/login.spec.ts`*
