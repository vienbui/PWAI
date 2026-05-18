---
name: implement-test
description: >
  Implements Playwright TypeScript automation tests from a test case document.
  Follows project conventions: test.describe blocks, step comments, locator
  strategy (getByRole, getByLabel, getByTestId, getByPlaceholder, CSS id),
  reusable helpers in helpers/, and JSDoc file headers. Saves spec to tests/ and
  creates or updates helper files as needed.
  Use when the user says "implement test", "automate test", "write playwright
  test", "code up the test cases", "implement automation", or references a
  specific TC-ID to automate.
---

# Implement Test

Generates a Playwright TypeScript spec file from a test case document, following
this project's established conventions.

---

## Phase 1 — Locate Inputs

1. Read `docs/` to find the target test case file (e.g., `NN-test-cases.md`).
   - If the user specifies a TC-ID (e.g., `TC-001`), find it in the doc.
   - If no test case doc exists, prompt: "Please run `create-test-cases` first."
2. Read `playwright.config.ts` — confirm `baseURL`, `timeout`, `actionTimeout`.
3. Read `helpers/auth.ts` — reuse `login()` and `futureDateValue()` if applicable.
4. Read any existing spec in `tests/` to confirm naming and structural conventions.

---

## Phase 2 — Plan the Implementation

Before writing code, outline:
- **Spec file name**: `tests/<feature-kebab-case>.spec.ts`
- **New helpers needed**: any reusable functions not already in `helpers/`
- **Locator strategy per element**: prefer in this order:
  1. `getByRole` — semantic, most resilient
  2. `getByLabel` — form fields with visible labels
  3. `getByTestId` — explicit `data-testid` attributes
  4. `getByPlaceholder` — inputs with placeholders
  5. `locator('#id')` — CSS id as last resort
  6. `locator('.class')` — only when no better option exists

---

## Phase 3 — Write the Spec File

Follow this exact file structure:

```typescript
/**
 * Test Suite  : <Suite Title>
 * Application : <AppName> — <URL>
 *
 * Scenario
 * ────────
 * 1. <Step summary>
 * 2. <Step summary>
 *
 * AI-Assisted QA Phase : Automation (Phase N of 5)
 * Derived from         : docs/NN-test-cases.md → TC-001
 */

import { test, expect } from '@playwright/test';
import { login } from '../helpers/auth';   // only if auth is needed

// ─── Test constants ───────────────────────────────────────────────────────────
const BASE_URL = '<baseURL>';

// ─────────────────────────────────────────────────────────────────────────────

test.describe('<Feature Name> — <Flow Type>', () => {

  test('<TC title as a sentence>', async ({ page }) => {

    // ── Step 1 : <Phase name> ─────────────────────────────────────────────
    // Actions for this phase...

    // ── Step 2 : <Phase name> ─────────────────────────────────────────────
    // Actions for this phase...

  });

});
```

### Coding rules

- **No magic strings**: extract repeated selectors/values into named constants.
- **Log key state**: use `console.log('[INFO] ...')` for dynamic values (IDs, counts).
- **Await all actions** — never fire-and-forget.
- **Assertions**: use `expect(...).toBeVisible()`, `toHaveText()`, `toContainText()`, `toBe()` — pick the most specific.
- **Timeouts**: rely on config defaults; add explicit timeout only when the step is known to be slow.
- **Unique test data**: append `Date.now()` to names/titles that must be unique across runs.
- **Phase separators**: use `// ── Step N : <Label> ────...` comments to match existing style.

---

## Phase 4 — Write / Update Helpers

If new reusable logic is needed (e.g., a `navigateToAdmin()` function):
- Add it to the appropriate file in `helpers/` or create a new `helpers/<domain>.ts`.
- Export with a JSDoc comment matching the style in `helpers/auth.ts`.
- Import it in the spec file.

---

## Phase 5 — Validate

Run the spec to confirm it compiles and executes:

```bash
npx playwright test tests/<filename>.spec.ts --headed
```

If it fails:
1. Read the error output.
2. Fix selector mismatches, timing issues, or logic errors.
3. Re-run until the test passes or the failure is a known app bug (document it).

---

## Phase 6 — Confirm

Report:
- Files created / modified
- Test cases covered (list TC-IDs)
- Pass/fail result of the validation run
