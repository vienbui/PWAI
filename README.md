# playwright-ai-qa

**AI-Assisted QA Demo** — EventHub Login Screen

This project demonstrates how a QA engineer can leverage AI (Claude + Cursor) across every stage of the testing lifecycle: from requirements analysis through automated test execution.

---

## AI-Assisted QA Workflow

```
Phase 1 ─ Analyze Requirement   →  docs/01-requirements-analysis_login.md
Phase 2 ─ Create Test Cases     →  docs/02-test-cases_login.md
Phase 3 ─ Implement Automation  →  tests/login.spec.ts
```

Each phase is driven by a **Cursor AI skill** — the AI reads the skill instructions and produces the corresponding artifact automatically.

---

## What Is Being Tested

**Target app:** `https://eventhub.rahulshettyacademy.com/login`

| Test Case | Scenario                        | Priority |
|-----------|---------------------------------|----------|
| TC-001    | Valid credentials → logged in   | P0       |
| TC-002    | Wrong password → error shown    | P1       |
| TC-003    | Empty email → blocked           | P1       |
| TC-004    | Empty password → blocked        | P1       |

---

## Project Structure

```
playwright-ai-qa/
├── .claude/skills/             ← AI skill definitions (analyze, test-cases, implement)
├── docs/
│   ├── 01-requirements-analysis_login.md   ← Phase 1 output
│   └── 02-test-cases_login.md              ← Phase 2 output
├── helpers/
│   └── auth.ts                       ← Reusable login() helper
├── tests/
│   └── login.spec.ts                 ← Phase 3 output — 4 automated tests
├── playwright.config.ts
├── package.json
└── README.md
```

---

## Setup

**Prerequisites:** Node.js ≥ 18

```bash
npm install
npx playwright install chromium
```

---

## Running Tests

```bash
# Headless (default)
npm test

# With visible browser
npm run test:headed

# Step-through debugger
npm run test:debug
```

---

## Viewing the Report

```bash
npm run report
```

---

## Test Credentials

| Field    | Value                   |
|----------|-------------------------|
| Email    | `chloeauto@example.com` |
| Password | `Test@123`              |

*Public practice application — demo credentials only.*
