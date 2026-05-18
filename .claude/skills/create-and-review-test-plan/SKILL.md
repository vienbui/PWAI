---
name: create-and-review-test-plan
description: >
  Orchestrates the full test plan creation + multi-agent review pipeline in one
  command. Phase 1: generates the test plan (using the test-plan skill logic).
  Phase 2: immediately launches 5 parallel sub-agent reviewers against the
  generated output. Phase 3: aggregates scores, decides PASS or REFINE, and
  optionally applies fixes in a second loop. Use when the user says "create and
  review test plan", "generate and review test plan", "build test plan with
  review", or "create test plan then run sub agents".
---

# Create and Review Test Plan (Orchestrator)

Runs the full pipeline: generate → 5 parallel sub-agent reviews → aggregate →
refine if needed. One command, production-ready output.

---

## Phase 1 — Generate the Test Plan

Follow the complete test-plan skill logic:

1. **Locate the requirements** — inline text, `.md`, `.txt`, `.pdf`, or `.docx`.
   - If not provided, ask: "Please paste or point me to the requirements."
   - Read fully before writing anything.

2. **Analyze silently** — extract: features, user roles, ACs, data flows, implicit
   requirements, and ambiguities.

3. **Write the test plan** with these required sections:
   - `1. Test Plan — [Project Name]` — one-paragraph overview
   - `2. Scope` — In Scope (tied to requirements) + Out of Scope (with reasons)
   - `3. Risk Analysis` — table: Risk · Likelihood · Impact · Mitigation
   - `4. Test Strategy` — testing types (justified) · priority · environment ·
     test data strategy · tools
   - `5. Entry & Exit Criteria` — specific, verifiable conditions
   - `6. Test Scenarios` — grouped by feature; ID TS-001…; Type; Priority P0–P3;
     Expected Result; cover happy/negative/boundary paths
   - `7. Traceability Matrix` — REQ-ID → TS-IDs; ✅/⚠️/❌ coverage; gap notes

4. **Save** to `docs/test-plan.md`.

5. Print: "Test plan generated — N scenarios across M features. Starting
   sub-agent review pipeline..."

---

## Phase 2 — Run 5 Sub-Agent Reviews in Parallel

> Run all 5 reviewers before computing any scores. Present all 5 outputs
> together, labelled clearly. Do NOT wait for user input between reviewers.

---

### [SUB-AGENT 1 / 5] — Scope & Coverage Validator

**Check:**
- Every requirement/feature has an In Scope entry OR an explicit Out of Scope
  exclusion with a reason
- Out of Scope items have justification (not just listed)
- Scope boundaries precise enough that two engineers would agree
- Implicit requirements captured (error handling, auth, basic security)

**Score:** `(requirements_accounted_for / total_requirements) × 10`

```
SCOPE SCORE: X/10
ISSUES:
  [SCOPE-001] [high|medium|low] <requirement or gap> → <fix>
```

---

### [SUB-AGENT 2 / 5] — Risk Analysis Reviewer

**Check:**
- ≥ 5 risks for non-trivial plans; each has Likelihood · Impact · Mitigation
- Risks are project-specific (not generic boilerplate)
- Security / auth risks present if sessions or PII involved
- Ambiguous requirements flagged as risks
- Mitigations are concrete actions, not "monitor the situation"

**Score:** 10 for 5+ specific risks with concrete mitigations; deduct per gap.

```
RISK SCORE: X/10
ISSUES:
  [RISK-001] [high|medium|low] <risk gap> → <fix>
```

---

### [SUB-AGENT 3 / 5] — Test Strategy Soundness Reviewer

**Check:**
- Testing types justified with "why this applies here" — not just named
- Priority order stated and rational
- Environment section: URL · browser · credentials · workers
- Test data strategy: how uniqueness is achieved per run
- Tools match what the project actually uses
- Unused testing types explicitly excluded with reason

```
STRATEGY SCORE: X/10
ISSUES:
  [STRAT-001] [high|medium|low] <gap> → <fix>
```

---

### [SUB-AGENT 4 / 5] — Scenario Quality & Completeness Reviewer

**Check per feature group:**
- ≥ 1 happy-path scenario
- ≥ 1 negative/error scenario for every user-input feature
- Boundary scenario where numeric/date/quantity constraints exist
- Descriptions are specific (observable inputs + observable expected results)
- Expected results are verifiable — not "works correctly"
- TS-IDs sequential, no gaps
- Priority labels rational

**Missing scenario categories to flag:**
- Authorization / role enforcement
- Session management (timeout, concurrent sessions)
- Data integrity / state persistence

```
SCENARIOS SCORE: X/10
ISSUES:
  [SCEN-001] [high|medium|low] <TC or feature affected> → <fix>
```

---

### [SUB-AGENT 5 / 5] — Traceability Matrix Validator

**Steps:**
1. Extract all REQ-IDs from Scope section.
2. For each REQ, verify ≥ 1 TS-ID in the traceability table.
3. Verify all TS-IDs in the table exist in the Scenarios section.
4. Check coverage labels (✅/⚠️/❌) are accurate.
5. Check ⚠️/❌ rows have gap notes.
6. Flag orphaned scenarios (in table but not mapped to any REQ).

```
TRACEABILITY SCORE: X/10
COVERAGE MATRIX:
  REQ-001: ✅ [TS-001, TS-002]
  REQ-002: ⚠️ [TS-003] — only happy-path mapped
ISSUES:
  [TRACE-001] [high|medium|low] <gap> → <fix>
```

---

## Phase 3 — Aggregate & Decide

**Composite score:**
```
composite = (Scope × 0.25) + (Risk × 0.20) + (Strategy × 0.20)
          + (Scenarios × 0.25) + (Traceability × 0.10)
```

**Decision gate:**
- composite ≥ 7.5 → **PASS**
- composite < 7.5 → **REFINE** (auto-apply fixes, then re-review once)

**Self-reflection:**
> "Would any unfixed issue allow a real production defect to go untested?"
> If yes → escalate to REFINE regardless of composite score.

**Issue consolidation:** merge cross-agent issues with the same root cause;
keep highest severity.

---

## Phase 4 — Print Consolidated Review Report

```markdown
## Test Plan Review Report — [Project Name]

**File:** docs/test-plan.md
**Generated + Reviewed:** <Month Year>
**Pipeline:** 5 sub-agents · 1 refinement loop max

### Composite Score
| Sub-Agent (Dimension) | Score | Weight | Weighted |
|-----------------------|-------|--------|---------|
| Scope Validator       | X/10  | 25%    | X.X     |
| Risk Reviewer         | X/10  | 20%    | X.X     |
| Strategy Reviewer     | X/10  | 20%    | X.X     |
| Scenario Reviewer     | X/10  | 25%    | X.X     |
| Traceability Checker  | X/10  | 10%    | X.X     |
| **COMPOSITE**         |       |        | **X.X** |

**Decision:** PASS ✅ / REFINE 🔄

### All Issues (priority order)
| ID         | Sev.   | Agent         | Description | Suggested Fix |
|------------|--------|---------------|-------------|---------------|
| SCEN-001   | high   | Scenarios     | ...         | ...           |
| RISK-002   | medium | Risk          | ...         | ...           |

### Self-Reflection
<one sentence>
```

---

## Phase 5 — Auto-Refinement (if REFINE)

Apply fixes directly to `docs/test-plan.md`:

1. Fix **all high** severity issues.
2. Fix **all medium** severity issues with a clear correction.
3. Re-run Sub-Agent 4 (Scenarios) and Sub-Agent 5 (Traceability) on changed
   sections only — targeted re-check, not full re-review.
4. Recompute composite score.
5. Append `## Review Changelog` section with issue IDs and changes made.

If composite still < 7.5 after refinement, list remaining blockers and ask the
user for clarification on ambiguous requirements before a second loop.

---

## Phase 6 — Final Confirmation

Print:
- Final composite score + PASS/REFINE decision
- Total issues found / fixed / remaining
- Files written: `docs/test-plan.md`
- Recommended next steps:
  - If PASS → run `create-test-cases` to generate detailed TC-IDs
  - If REFINE → clarify flagged requirements, then re-run this skill
