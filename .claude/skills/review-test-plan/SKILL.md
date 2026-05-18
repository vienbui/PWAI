---
name: review-test-plan
description: >
  Runs a 5-perspective sub-agent review pipeline on a test plan document.
  Reviews scope completeness, risk analysis quality, test strategy soundness,
  scenario coverage (happy/negative/boundary), and traceability matrix accuracy.
  Produces a composite quality score (1–10) with a prioritized issue list and
  optional inline fixes. Use when the user says "review test plan", "validate
  test plan", "check my test plan", "QA the test plan", or immediately after
  running the test-plan skill.
---

# Review Test Plan

Applies a 5-agent review pipeline to a test plan document, scoring quality and
producing a prioritized issue list with optional auto-refinement.

---

## Phase 1 — Locate Input

1. Find `docs/test-plan.md` or the most recent `*test-plan*.md` in `docs/`.
   - If the user names a specific file, use that.
   - If none found, ask: "Please run the test-plan skill first, or paste the file path."
2. Also read the source requirements document if referenced in the test plan header.
3. Read both files fully before proceeding.

---

## Phase 2 — Run Sub-Agent Reviews

Run each reviewer in sequence. Output each as a clearly labelled block with
score and issues.

---

### Agent 1 — Scope & Coverage Validator

**Goal:** Verify the In Scope / Out of Scope sections are complete and honest.

**Check:**
- Every requirement/feature from the source doc has an In Scope entry or an
  explicit Out of Scope exclusion with a reason
- Out of Scope items have a justification (not just listed)
- No requirement appears in both In Scope and Out of Scope
- Implicit requirements captured (error handling, auth, basic security)
- Scope boundaries are precise enough that two engineers would agree on them

**Score:**
- 10 = every req mapped, OOS justified, no ambiguity
- 7  = 1–2 reqs missing or OOS reason absent
- < 5 = major features unaccounted for

**Output:**
```
SCOPE SCORE: X/10
ISSUES:
  [SCOPE-001] [high|medium|low] <description> → <suggestion>
```

---

### Agent 2 — Risk Analysis Reviewer

**Goal:** Assess whether the risk table identifies real, project-specific risks.

**Check:**
- ≥ 5 risks identified (for non-trivial plans)
- Each risk has: description · Likelihood (Low/Med/High) · Impact · Mitigation
- Risks are specific to THIS project — not generic boilerplate (e.g., "network may be slow")
- Security / auth risks present if the system handles user sessions or PII
- Ambiguous/vague requirements flagged as risks
- At least one risk about test data or environment stability
- Mitigations are actionable, not "monitor the situation"

**Score:**
- 10 = 5+ specific risks, all fields complete, security covered, mitigations concrete
- 7  = 3–4 risks, most fields complete, minor generics
- < 5 = ≤ 2 risks, or mitigations are all "N/A" / generic

**Output:**
```
RISK SCORE: X/10
ISSUES:
  [RISK-001] [high|medium|low] <description> → <suggestion>
```

---

### Agent 3 — Test Strategy Soundness Reviewer

**Goal:** Verify the strategy is appropriate for the requirements and not just a checklist.

**Check:**
- Testing types listed are justified ("why this type applies here") — not just named
- Priority order is stated and rational (P0 scenarios protect the core contract)
- Environment section is specific (URL, browser, credentials, workers setting)
- Test data strategy is concrete: how is unique/isolated data created per run?
- Tools section matches what the project actually uses
- If automation is mentioned, CI integration approach is described
- "Not applied" types are explicitly excluded with a reason

**Score:**
- 10 = all elements present, justified, specific to this project
- 7  = most present; tools or data strategy vague
- < 5 = generic strategy copy-paste, no project-specific details

**Output:**
```
STRATEGY SCORE: X/10
ISSUES:
  [STRAT-001] [high|medium|low] <description> → <suggestion>
```

---

### Agent 4 — Scenario Quality & Completeness Reviewer

**Goal:** Assess whether test scenarios are specific, correctly typed, and cover
all required paths.

**Check each scenario group for:**
- At least 1 happy-path scenario per feature
- At least 1 negative/error scenario per user-input feature
- Boundary scenarios where numeric, date, or quantity constraints exist
- Scenario descriptions are specific (not "test the form" but "Submit form with
  valid data → toast X appears")
- Expected results are observable and verifiable (not "works correctly")
- IDs are sequential with no gaps (TS-001, TS-002, ...)
- Priority labels (P0–P3) assigned and rational

**Also check for missing scenario categories:**
- Authorization/role enforcement scenarios
- Session management (login timeout, concurrent sessions)
- Data integrity scenarios (does state persist correctly?)

**Score:**
- 10 = full path coverage, specific descriptions, no ID gaps
- 7  = some negative/boundary scenarios missing; descriptions mostly specific
- < 5 = only happy-path, vague descriptions, or major ID gaps

**Output:**
```
SCENARIOS SCORE: X/10
ISSUES:
  [SCEN-001] [high|medium|low] <description> → <suggestion>
```

---

### Agent 5 — Traceability Matrix Validator

**Goal:** Ensure every requirement is traceable to ≥ 1 test scenario and that
coverage flags are accurate.

**Steps:**
1. Extract all requirement IDs from the In Scope section.
2. For each REQ-ID, check the traceability table: is it mapped to ≥ 1 TS-ID?
3. Verify the TS-IDs listed in the table actually exist in the Scenarios section.
4. Check coverage column accuracy: ✅ Full / ⚠️ Partial / ❌ Not covered — are
   these labels correct?
5. Check: does any scenario in the table lack a requirement mapping (orphaned test)?
6. Check: are gap notes present for every ⚠️ or ❌ entry?

**Score:**
- 10 = all reqs mapped, TS-IDs valid, gap notes present for partials
- 7  = 1–2 reqs unmapped or 1–2 orphaned scenarios
- < 5 = significant traceability gaps or inaccurate coverage labels

**Output:**
```
TRACEABILITY SCORE: X/10
COVERAGE MATRIX:
  REQ-001: ✅ [TS-001, TS-002]
  REQ-002: ⚠️ [TS-003] — only happy-path covered
ISSUES:
  [TRACE-001] [high|medium|low] <description> → <suggestion>
```

---

## Phase 3 — Aggregate & Decide

**Composite score:**
```
composite = (Scope × 0.25) + (Risk × 0.20) + (Strategy × 0.20)
          + (Scenarios × 0.25) + (Traceability × 0.10)
```

**Decision gate:**
- composite ≥ 7.5 → **PASS** — test plan is ready for `create-test-cases`
- composite < 7.5 → **REFINE** — apply fixes before proceeding

**Self-reflection (always run):**
> "Would any unfixed issue cause a real defect to go untested?"
> If yes → escalate to REFINE regardless of composite score.

**Issue deduplication:** merge cross-agent issues with the same root cause;
keep highest severity and most actionable description.

---

## Phase 4 — Report

```markdown
## Test Plan Review Report

**File:** docs/test-plan.md (or named file)
**Feature/Project:** <name from test plan header>
**Reviewed:** <Month Year>

### Scores
| Dimension       | Score | Weight | Weighted |
|-----------------|-------|--------|---------|
| Scope           | X/10  | 25%    | X.X     |
| Risk Analysis   | X/10  | 20%    | X.X     |
| Strategy        | X/10  | 20%    | X.X     |
| Scenarios       | X/10  | 25%    | X.X     |
| Traceability    | X/10  | 10%    | X.X     |
| **Composite**   |       |        | **X.X** |

**Decision:** PASS / REFINE

### Prioritized Issues
| ID         | Severity | Agent          | Description | Suggestion |
|------------|----------|----------------|-------------|------------|
| SCEN-001   | high     | Scenarios      | ...         | ...        |
...

### Self-Reflection
<one-sentence rationale>
```

---

## Phase 5 — Optional Refinement

If decision = REFINE and the user confirms, apply fixes to `docs/test-plan.md`:

1. Fix all **high** severity issues.
2. Fix **medium** severity issues with a clear correction.
3. Re-run the Scope Validator and Scenario Reviewer on changed sections only.
4. Append a `## Review Changelog` section listing changes with issue IDs.
5. Recompute composite score; report final result.

---

## Phase 6 — Confirm

Print:
- Final composite score + decision
- Issues fixed vs. remaining
- Next step: `create-test-cases` if PASS, or re-run if REFINE
