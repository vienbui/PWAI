---
name: review-requirement-analysis
description: >
  Runs a multi-perspective sub-agent review on a requirements analysis document
  produced by the analyze-requirement skill. Checks completeness of AC capture,
  risk analysis quality, scope clarity, role coverage, and traceability. Reports
  a composite quality score (1–10) with a prioritized issue list and optional
  inline refinement. Use when the user says "review requirement analysis",
  "validate requirements", "check my requirements doc", or immediately after
  running analyze-requirement.
---

# Review Requirement Analysis

Applies a 4-perspective sub-agent review pipeline to a requirements analysis
document, producing a scored report and an optional refined version.

---

## Phase 1 — Locate Input

1. Read `docs/` to find the relevant `*-requirements-analysis.md`.
   - If the user names a feature, find the matching file.
   - If none exists, prompt: "Please run `analyze-requirement` first."
2. Read the full document before proceeding.

---

## Phase 2 — Run Sub-Agent Reviews (simulate in sequence)

Run each reviewer perspective below. Output each result as a clearly labelled
section with a score and issue list.

---

### Reviewer 1 — Completeness Checker

**Goal:** Verify that all requirements dimensions are captured.

**Check for:**
- Feature overview present and unambiguous
- All user roles identified (Admin, User, Guest, etc.)
- Entry points and primary capabilities listed
- User journey flow described (step sequence)
- At least one success criterion per sub-feature
- Out-of-scope items explicitly stated

**Score:** `(dimensions_present / 6) × 10`

**Output:**
```
COMPLETENESS SCORE: X/10
PRESENT: [list of present dimensions]
ISSUES:
  [COMP-001] [high|medium|low] <description> → <suggestion>
```

---

### Reviewer 2 — Risk Analysis Validator

**Goal:** Assess quality of the risk analysis section.

**Check for:**
- At least 3 risks identified
- Each risk has: description · likelihood (Low/Med/High) · impact · mitigation
- Security-related risks included (auth, data exposure, injection)
- No mitigation listed as "N/A" without justification

**Score:**
- 10 = 4+ risks, all fields complete, security covered
- 7  = 2–3 risks, most fields complete
- < 5 = ≤ 1 risk or mitigations missing

**Output:**
```
RISK SCORE: X/10
ISSUES:
  [RISK-001] [high|medium|low] <description> → <suggestion>
```

---

### Reviewer 3 — UI / Element Coverage Checker

**Goal:** Verify that all interactive elements are documented.

**Check for:**
- Each UI element has: name · locator type · constraint/validation rule
- Input fields document their format constraints (max length, regex, required)
- Error states are mentioned (what the user sees on failure)
- Any async behavior (loading states, polling) is noted

**Score:** `(elements_with_full_detail / total_elements) × 10`

**Output:**
```
UI COVERAGE SCORE: X/10
ISSUES:
  [UI-001] [high|medium|low] <description> → <suggestion>
```

---

### Reviewer 4 — Test Objective Alignment Checker

**Goal:** Confirm that test objectives are clear, testable, and complete.

**Check for:**
- ≥ 1 test objective per sub-feature
- Each objective is observable and verifiable (not vague like "works correctly")
- Objectives reference both positive (happy-path) and negative scenarios
- Out-of-scope boundaries are explicit enough to prevent scope creep

**Score:**
- 10 = all objectives measurable, both +/- covered, scope clear
- 7  = most objectives measurable, one dimension missing
- < 5 = vague objectives or no negative scenario objectives

**Output:**
```
OBJECTIVES SCORE: X/10
ISSUES:
  [OBJ-001] [high|medium|low] <description> → <suggestion>
```

---

## Phase 3 — Aggregate Results

Compute the composite score:

```
composite = (Completeness × 0.35) + (Risk × 0.25) + (UI Coverage × 0.20) + (Objectives × 0.20)
```

**Decision gate:**
- composite ≥ 7.5 → **PASS** — document is ready for `create-test-cases`
- composite < 7.5 → **REFINE** — apply fixes before proceeding

**Self-reflection check (always run):**
> "Would any unfixed issue here cause test cases to miss a real defect?"
> If yes → escalate to REFINE regardless of composite score.

**Compile issue list:** sort by severity (high → medium → low), deduplicate across reviewers.

---

## Phase 4 — Report

Print a structured report:

```markdown
## Requirements Analysis Review Report

**Feature:** <name>
**File:** docs/NN-requirements-analysis.md
**Reviewed:** <Month Year>

### Scores
| Dimension       | Score | Weight | Weighted |
|-----------------|-------|--------|---------|
| Completeness    | X/10  | 35%    | X.X     |
| Risk Analysis   | X/10  | 25%    | X.X     |
| UI Coverage     | X/10  | 20%    | X.X     |
| Test Objectives | X/10  | 20%    | X.X     |
| **Composite**   |       |        | **X.X** |

**Decision:** PASS / REFINE

### Issues (priority order)
| ID       | Severity | Description | Suggestion |
|----------|----------|-------------|------------|
| COMP-001 | high     | ...         | ...        |
...

### Self-Reflection
<one-sentence note on whether any issue could allow a real defect to slip>
```

---

## Phase 5 — Optional Refinement

If decision = REFINE and the user confirms, apply fixes directly to the
`docs/NN-requirements-analysis.md` file:

- Address all **high** severity issues.
- Address all **medium** severity issues where a clear fix exists.
- Append a `## Review Changelog` section at the bottom listing changes made.

After refinement, re-run Phases 2–3 to confirm the composite score improved.

---

## Phase 6 — Confirm

Print:
- Final composite score
- Decision (PASS / REFINE)
- Count of issues fixed (if refinement was applied)
- Next step: `create-test-cases` if PASS, or re-run review if REFINE
