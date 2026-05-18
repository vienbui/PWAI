---
name: create-test-cases
description: >
  Creates structured, step-by-step test cases from a requirements analysis
  document for a Playwright TypeScript project. Covers happy path, edge cases,
  and negative scenarios. Assigns priority (P0/P1/P2), type (E2E/Integration/
  Unit), and automation status. Saves output to docs/NN-test-cases.md following
  the project's existing doc format.
  Use when the user says "create test cases", "write test cases", "generate test
  cases", "design test cases", or "what should I test for".
---

# Create Test Cases

Produces a structured test case document from a requirements analysis, saving it
to `docs/` in the project's established format.

---

## Phase 1 — Locate the Requirements

1. Read `docs/` to find the relevant requirements analysis file.
   - If the user names a feature, find the matching `*-requirements-analysis.md`.
   - If none exists, prompt: "Please run the `analyze-requirement` skill first, or paste the requirement here."
2. Read the requirements file fully before writing any test cases.

---

## Phase 2 — Design the Test Cases

For each feature area identified in the requirements, design test cases covering:

| Category | Description |
|----------|-------------|
| **Happy path** | The ideal, successful user flow end-to-end |
| **Edge cases** | Boundary values, minimum/maximum inputs, timing edge cases |
| **Negative cases** | Invalid input, missing required fields, unauthorized access |
| **Data integrity** | State changes that must persist (e.g., seat count reduction) |

Assign each test case:
- **TC-ID**: Sequential, e.g. `TC-001`, `TC-002`
- **Priority**: `P0` (critical/blocker), `P1` (high), `P2` (medium)
- **Type**: `End-to-End`, `Integration`, `Unit`, `Regression`
- **Automation**: `⚙️` (to be automated) or `🔲` (manual)

---

## Phase 3 — Write the Document

Determine the next sequence number from existing docs in `docs/`.
Save to `docs/NN-test-cases.md` using this structure:

```markdown
# Test Cases
**AI-Assisted QA — Phase 2**
**Application:** <AppName>
**Feature:** <Feature Name>
**Authored by:** Claude AI (Anthropic) · <Month Year>

---

## Legend

| Symbol | Meaning          |
|--------|------------------|
| ✅      | Pass / Done       |
| ❌      | Fail              |
| ⚙️      | Automated        |
| 🔲      | Manual / Pending  |

---

## TC-001 — <Test Case Title>

**Priority:** P0
**Type:** End-to-End · Regression
**Automation:** ⚙️ `tests/<filename>.spec.ts`

### Pre-conditions
- <Pre-condition 1>
- <Pre-condition 2>

---

### Step-by-Step

#### Phase A — <Phase Name>

| Step | Action | Expected Result |
|------|--------|-----------------|
| A1   | ...    | ...             |

#### Phase B — <Phase Name>

| Step | Action | Expected Result |
|------|--------|-----------------|
| B1   | ...    | ...             |

---

### Assertions

| # | Assertion | Type |
|---|-----------|------|
| 1 | ...       | Functional |

---

## TC-002 — <Next Test Case>
...
```

---

## Phase 4 — Confirm

Print the saved file path, a count of test cases created, and a breakdown by priority.
Suggest the next step: run `implement-test` skill to automate the P0 test cases.
