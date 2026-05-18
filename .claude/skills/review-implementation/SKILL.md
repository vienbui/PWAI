---
name: review-implementation
description: >
  Runs a 4-perspective sub-agent review on a Playwright TypeScript spec file
  produced by the implement-test skill. Reviews locator strategy quality,
  assertion strength, flaky-test patterns, and code duplication / reuse.
  Produces a composite score (1–10) with a prioritized issue list and applies
  inline code fixes. Use when the user says "review implementation", "review
  my playwright test", "code review the spec", "check for flaky tests", or
  immediately after running implement-test.
---

# Review Implementation

Applies a 4-agent code-review pipeline to a Playwright TypeScript spec file,
scoring quality and applying targeted fixes.

---

## Phase 1 — Locate Inputs

1. Find the spec file in `tests/` (match by feature name or TC-ID).
2. Read `playwright.config.ts` — confirm `baseURL`, timeouts.
3. Read `helpers/auth.ts` and any other helpers imported by the spec.
4. Read the corresponding `docs/NN-test-cases.md` to verify TC coverage.

---

## Phase 2 — Run Sub-Agent Reviews

---

### Agent 1 — Locator Strategy Reviewer

**Goal:** Ensure locators are resilient, semantic, and maintainable.

**Preferred locator hierarchy (rank 1 = best):**
1. `getByRole` — semantic ARIA role
2. `getByLabel` — form fields with visible labels
3. `getByTestId` — `data-testid` attributes
4. `getByPlaceholder` — inputs with placeholder text
5. `locator('#id')` — CSS ID
6. `locator('.class')` — CSS class (last resort; flag as risk)
7. `locator('xpath=...')` — flag as **high** risk; propose alternative

**Check each locator in the spec:**
- Is it using the most resilient strategy available?
- Does it select a unique element? (no chained nth() as first resort)
- Are dynamic text values extracted as constants, not inlined?
- Are locators extracted to named variables when used > once?

**Score:**
- 10 = all getByRole/getByLabel/getByTestId, no XPath, no fragile classes
- 7  = mostly good; 1–2 CSS class locators with no better option
- < 5 = XPath or fragile CSS chains present

**Output:**
```
LOCATOR SCORE: X/10
ISSUES:
  [LOC-001] [high|medium|low] Line <N>: <locator> → replace with <suggestion>
```

---

### Agent 2 — Assertion Strength Reviewer

**Goal:** Verify assertions are specific, targeted, and catch real regressions.

**Patterns to flag as weak:**
- `expect(page).toHaveURL(...)` alone — missing content assertion
- `toBeVisible()` with no content check — confirms element exists, not correct data
- `toContainText()` on a very generic string (e.g., "Success") — too broad
- Missing assertion for a state change (e.g., count decrease, record deleted)
- `toBe(true)` / `toBe(false)` on DOM attributes — use semantic matcher instead
- Assertions after `waitForTimeout()` — timing-coupled, flaky

**Ideal assertions:**
- `toHaveText('<exact expected text>')` over `toContainText`
- `toHaveValue()` for form inputs
- `toHaveCount(N)` for list length
- `toHaveURL(/exact-path/)` for navigation
- `not.toBeVisible()` for elements that must disappear

**Score:**
- 10 = all assertions are specific and state-verifying
- 7  = assertions present; some could be tightened
- < 5 = generic or missing assertions on critical steps

**Output:**
```
ASSERTION SCORE: X/10
ISSUES:
  [ASRT-001] [high|medium|low] Line <N>: <weak pattern> → <stronger alternative>
```

---

### Agent 3 — Flaky Test Pattern Detector

**Goal:** Identify patterns that cause non-deterministic test failures.

**Known flaky patterns to detect:**

| Pattern | Risk Level | Detection |
|---------|------------|-----------|
| `waitForTimeout(N)` (arbitrary sleep) | High | Any `waitForTimeout` call |
| `page.waitForSelector` without actionable state | Medium | No `{ state: 'visible' }` option |
| Clicking before `waitFor` / `toBeVisible` | High | Click without preceding await/assertion |
| Hard-coded OTP / token values | High | Literal OTP string in test |
| External API calls in test (no mock) | High | `fetch()` or axios in spec body |
| `Date.now()` not used for unique test data | Medium | Shared static test data strings |
| Missing `test.afterEach` cleanup | Medium | Persistent state left between tests |
| Assertions inside `waitForFunction` | Medium | Complex polling logic |
| Sequential tests sharing state | High | `test.describe` with no `beforeEach` reset |

**Score:** `10 − (3 × high_flaky) − (1.5 × medium_flaky)`

**Output:**
```
FLAKINESS SCORE: X/10
ISSUES:
  [FLAK-001] [high|medium|low] Line <N>: <pattern> → <fix>
```

---

### Agent 4 — Code Quality & Reuse Reviewer

**Goal:** Ensure DRY principles, naming conventions, and project style compliance.

**Check:**
- Magic strings: repeated selectors/URLs should be extracted to `const` at top of file
- Repeated logic: if login steps appear in 2+ tests, `login()` helper must be used
- File header: JSDoc block present with Test Suite, Application, TC-IDs, Phase
- Phase separators: `// ── Step N : <Label> ──────` style comments present
- `console.log('[INFO] ...')` for dynamic values (IDs, timestamps)
- Test isolation: no shared mutable state between `test()` blocks
- Naming: `test.describe` and `test()` names match TC document titles
- Unused imports / variables
- `async/await` consistency: no `.then()` chains mixed with `await`

**Score:**
- 10 = DRY, well-named, follows all project conventions
- 7  = minor duplication or style issues
- < 5 = significant duplication or missing conventions

**Output:**
```
CODE QUALITY SCORE: X/10
ISSUES:
  [CODE-001] [high|medium|low] <description> → <fix>
```

---

## Phase 3 — Aggregate & Decide

**Composite score:**
```
composite = (Locator × 0.30) + (Assertions × 0.30) + (Flakiness × 0.25) + (Code Quality × 0.15)
```

**Decision gate:**
- composite ≥ 7.5 → **PASS** — spec is ready to run and ship
- composite < 7.5 → **REFINE** — apply fixes (up to 2 loops)

**Self-reflection (always run):**
> "Would any unfixed issue cause this test to pass when the feature is broken?"
> If yes → escalate to REFINE regardless of composite score.

---

## Phase 4 — Report

```markdown
## Implementation Review Report

**Spec:** tests/<filename>.spec.ts
**TC Coverage:** TC-001, TC-002, ...
**Reviewed:** <Month Year>

### Scores
| Dimension       | Score | Weight | Weighted |
|-----------------|-------|--------|---------|
| Locator Quality | X/10  | 30%    | X.X     |
| Assertion Strength | X/10 | 30%  | X.X     |
| Flakiness Risk  | X/10  | 25%    | X.X     |
| Code Quality    | X/10  | 15%    | X.X     |
| **Composite**   |       |        | **X.X** |

**Decision:** PASS / REFINE

### Prioritized Issues
| ID       | Severity | Line | Description | Fix |
|----------|----------|------|-------------|-----|
| FLAK-001 | high     | 42   | ...         | ... |
...

### Self-Reflection
<one-sentence note>
```

---

## Phase 5 — Apply Fixes

If decision = REFINE (or user requests fixes):

1. Fix all **high** severity issues directly in the spec file.
2. Fix all **medium** severity issues where the fix is clear and safe.
3. Re-run the Flakiness Detector and Assertion Reviewer on the modified sections.
4. Validate the spec compiles:
   ```bash
   npx playwright test tests/<filename>.spec.ts --dry-run
   ```
5. If compilation passes, attempt a headed run:
   ```bash
   npx playwright test tests/<filename>.spec.ts --headed
   ```
6. Report pass/fail result; if fail, diagnose and fix before handing back.

---

## Phase 6 — Confirm

Print:
- Final composite score + decision
- Issues fixed vs. remaining
- Test run result (pass / fail / compile-only)
- Next step: CI integration or `create-test-cases` for remaining TC-IDs
