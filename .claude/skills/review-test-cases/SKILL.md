---
name: review-test-cases
description: >
  Runs a 5-perspective sub-agent review pipeline on a test cases document
  produced by the create-test-cases skill. Reviews requirement coverage, edge
  case completeness, test quality (assertion strength), consistency, and
  automation feasibility. Produces a composite score (1–10) with a prioritized
  issue list and optional auto-refinement. Use when the user says "review test
  cases", "validate test cases", "check my test cases", "QA the test cases",
  or immediately after running create-test-cases.
---

# Review Test Cases

Applies the full 5-agent review pipeline to a test case document, producing
a scored report with prioritized issues and an optional refined version.

---

## Phase 1 — Locate Inputs

1. Find `docs/NN-test-cases.md` (match by feature name if specified).
2. Also read the corresponding `docs/NN-requirements-analysis.md` — needed for
   the Coverage Reviewer. If not found, ask the user to provide requirements text.
3. Read both files fully before proceeding.

---

## Phase 2 — Run Sub-Agent Reviews (simulate in sequence)

Output each reviewer's result as a clearly labelled section.

---

### Agent 1 — Requirement Coverage Reviewer

**Goal:** Every acceptance criterion maps to ≥ 1 test case.

**Steps:**
1. Extract all ACs and user-story scenarios from the requirements doc.
2. For each AC, scan test case titles + steps for explicit coverage.
3. `coverage_score = (covered_ACs / total_ACs) × 10`

**Also check:**
- All user roles covered (e.g., both Admin and User flows)
- At least one happy-path test per major feature area
- API / backend behaviors covered if mentioned in requirements

**Output:**
```
COVERAGE SCORE: X/10
COVERED ACs: [list]
ISSUES:
  [COV-001] [high|medium|low] Missing AC: "<AC text>" → Add TC: <suggestion>
```

---

### Agent 2 — Edge Case Reviewer

**Goal:** Identify missing boundary, negative, and adversarial scenarios.

**Check for presence of tests in these categories:**

| Category | Example |
|----------|---------|
| Boundary values | min, max, min−1, max+1 for numeric/date fields |
| Null / empty / whitespace | blank required fields, spaces-only inputs |
| Unauthorized access | unauthenticated user, wrong role, expired token |
| Concurrent / race conditions | simultaneous submissions, double-click |
| Injection attempts | SQL injection, XSS on user-input fields |
| Session / token expiry mid-flow | token expires between steps |
| Rate limiting / retry behavior | exceeding attempt limits |

**Score:** `(present_categories / 7) × 10`

**Output:**
```
EDGE CASE SCORE: X/10
PRESENT: [categories]
ISSUES:
  [EDGE-001] [high|medium|low] Missing: <category> → Example TC: <suggestion>
```

---

### Agent 3 — Test Quality Reviewer

**Goal:** Assess step clarity, assertion strength, and pre-condition completeness.

**Check each test case for:**
- Pre-conditions: all state assumptions explicitly listed
- Steps: each action has a clear, unambiguous "Action" + "Expected Result"
- Assertions section: ≥ 1 specific, verifiable assertion per test
- No "verify it works" or "check the page" — must be observable outcomes
- Data: specific test data values used, not placeholders like `<email>`

**Score:**
- 10 = all tests have strong assertions and clear steps
- 7  = most tests good; 1–2 have weak or missing assertions
- < 5 = majority have vague assertions or missing expected results

**Output:**
```
QUALITY SCORE: X/10
ISSUES:
  [QUAL-001] [high|medium|low] TC-00X: <problem> → <fix>
```

---

### Agent 4 — Consistency Checker

**Goal:** Enforce naming, ID sequencing, priority labeling, and format uniformity.

**Check:**
- TC-IDs: sequential with no gaps (TC-001, TC-002, ...)
- Priority labels: P0/P1/P2 only — none missing, none misassigned
- Duplicate test case titles (exact or near-exact)
- Step format: all steps use the same Action/Expected Result table structure
- Automation flag: every test case has ⚙️ or 🔲, not missing
- Phase headers: consistent naming style (e.g., "Phase A — Login" not "Step 1 Login")

**Score:** `10 − (2 × high_violations) − (1 × medium_violations)`

**Output:**
```
CONSISTENCY SCORE: X/10
ISSUES:
  [CONS-001] [high|medium|low] <violation> → <fix>
```

---

### Agent 5 — Automation Feasibility Reviewer

**Goal:** Flag test cases that carry high automation risk or need special handling.

**Check each test case marked ⚙️ for:**
- Dynamic elements: popups, iframes, shadow DOM, canvas — flag as risky
- OTP / email / SMS flows — requires interception strategy
- File upload/download — note browser-specific handling needed
- Time-dependent assertions (e.g., "wait for email") — flaky risk
- Third-party dependencies without mocks — external API calls in test
- Test data: is unique data strategy defined? (e.g., `Date.now()` suffix)
- Cross-browser concerns if applicable

**Score:**
- 10 = all ⚙️ tests are straightforwardly automatable
- 7  = some risks noted, mitigations suggested
- < 5 = majority have unresolved automation blockers

**Output:**
```
FEASIBILITY SCORE: X/10
ISSUES:
  [FEAS-001] [high|medium|low] TC-00X: <risk> → <mitigation>
```

---

## Phase 3 — Aggregate & Decide

**Composite score:**
```
composite = (Coverage × 0.30) + (Edge Cases × 0.25) + (Quality × 0.20)
          + (Consistency × 0.15) + (Feasibility × 0.10)
```

**Decision gate:**
- composite ≥ 7.5 → **PASS** — ready for `implement-test`
- composite < 7.5 → **REFINE** — apply fixes (up to 2 loops)

**Self-reflection (always run):**
> "Would any unfixed issue allow a production defect to go undetected?"
> If yes → escalate to REFINE regardless of composite score.

**Issue deduplication:** merge issues across agents that share the same root cause; keep the highest severity and the most actionable description.

---

## Phase 4 — Report

```markdown
## Test Cases Review Report

**Feature:** <name>
**File:** docs/NN-test-cases.md
**Reviewed:** <Month Year>

### Scores
| Dimension        | Score | Weight | Weighted |
|------------------|-------|--------|---------|
| Req. Coverage    | X/10  | 30%    | X.X     |
| Edge Cases       | X/10  | 25%    | X.X     |
| Test Quality     | X/10  | 20%    | X.X     |
| Consistency      | X/10  | 15%    | X.X     |
| Feasibility      | X/10  | 10%    | X.X     |
| **Composite**    |       |        | **X.X** |

**Decision:** PASS / REFINE

### Prioritized Issues
| ID       | Severity | Agent       | TC Affected | Description | Suggestion |
|----------|----------|-------------|-------------|-------------|------------|
| COV-001  | high     | Coverage    | —           | ...         | ...        |
...

### Self-Reflection
<one-sentence note>
```

---

## Phase 5 — Optional Refinement

If decision = REFINE and user confirms:

1. Fix all **high** severity issues in `docs/NN-test-cases.md`.
2. Fix **medium** severity issues where a clear correction exists.
3. Re-run Coverage Reviewer and Edge Case Reviewer on the changes only
   (targeted re-check — not a full re-review).
4. Append a `## Review Changelog` section listing every change with its issue ID.
5. Recompute composite score; if still < 7.5, note remaining blockers.

---

## Phase 6 — Confirm

Print:
- Final composite score + decision
- Issues fixed vs. remaining
- Next step: `implement-test` for P0 cases if PASS
