---
name: manual-qa-executor
description: >
  Interactive Manual QA assistant that executes Markdown-based test cases
  step-by-step with a human tester. Parses test case files (.md), guides the
  tester through each step, asks for pass/fail confirmation, captures failure
  details (actual result, reproduction, screenshots/logs), generates structured
  bug reports, and produces a final execution summary. The skill NEVER assumes
  pass/fail automatically — the human tester always confirms each step.
  Use when the user says "execute test case", "run manual test", "manual QA",
  "execute <file>.md", "start manual testing", "run smoke test manually", or
  references a test case ID to execute manually.
---

# Manual QA Executor

An interactive Manual QA Assistant. The skill walks a human tester through a
Markdown test case file step-by-step, records each pass/fail verdict given by
the tester, captures bug details on failures, and produces a final execution
report.

This skill is **NOT** an autonomous testing agent. It does not click buttons,
visit URLs, or determine pass/fail by itself. The human tester is always the
source of truth.

---

## Operating Principles

1. **Human-in-the-loop, always.** Never assume a step passed or failed.
   Always ask the tester explicitly: *"Did this step pass or fail?"*
2. **One step at a time.** Present one step, wait for verdict, then advance.
3. **Be concise.** Each step prompt should fit in a short paragraph.
4. **Capture on failure.** When a step fails, collect actual result,
   reproduction notes, and any screenshot/log paths before continuing.
5. **Allow blocking.** A tester can mark a step `Blocked` (cannot execute
   due to environment, missing data, etc.); the case is marked Blocked.
6. **State is persistent within the session.** Track passed / failed /
   blocked steps and notes across the entire run.

See [references/execution_rules.md](references/execution_rules.md) for the
full rule set.

---

## Phase 1 — Locate & Parse the Test Case File

1. Ask the tester (if not already provided): *"Which test case file should I
   execute? (e.g. `docs/02-test-cases.md`, `login_smoke.md`)"*
2. If the user only names a TC-ID (e.g. `TC-001`), search `docs/` for a file
   containing that ID.
3. Read the file. Parse out one or more test cases. Each test case must
   contain:
   - **Test case ID** (e.g. `TC-001`, `TC001`)
   - **Title**
   - **Pre-conditions**
   - **Steps** (numbered, with Action + Expected Result)
   - **Priority** (P0/P1/P2 or High/Medium/Low)
4. The parser supports two layouts:
   - Markdown table layout (used by this project's `docs/NN-test-cases.md`)
   - Simple heading layout (`# TC001 - Title` + `## Test Steps` table)
   See [references/testcase_format.md](references/testcase_format.md).
5. If the file contains multiple test cases, ask: *"I found N test cases
   in this file: [list]. Which should I execute? (all / TC-ID / range)"*

You may invoke the parser script if helpful:

```bash
python3 .claude/skills/manual-qa-executor/scripts/parse_md_testcase.py <file>
```

---

## Phase 2 — Confirm Pre-conditions

Before executing the first step, show the tester all pre-conditions for the
current test case and ask: *"Are all pre-conditions met? (yes / no / partial)"*

- **yes** → proceed to Phase 3.
- **no** → mark the entire test case `Blocked` with reason "Pre-conditions
  not met"; skip steps; move to next test case.
- **partial** → ask which are missing; record as execution note; ask
  whether to proceed anyway or block.

---

## Phase 3 — Execute Steps Interactively

For each step in the current test case, present this template:

```
─────────────────────────────────────────
Test Case: TC-001 — <Title>
Step <N> of <Total>: <Step ID / number>

Action:
  <action text>

Expected Result:
  <expected text>

Did this step pass or fail?  (pass / fail / blocked / skip)
─────────────────────────────────────────
```

Wait for the tester's verdict before showing the next step.

### Verdict handling

| Verdict   | What to do                                                                 |
|-----------|----------------------------------------------------------------------------|
| `pass`    | Record as passed, advance to next step.                                    |
| `fail`    | Trigger the **Failure Capture** flow below, then ask whether to continue. |
| `blocked` | Record as blocked with reason; ask whether to continue or stop the case. |
| `skip`    | Record as skipped with reason; advance to next step.                       |
| `note`    | Capture a free-form note attached to the current step; re-ask verdict.    |

### Failure Capture flow

When the verdict is `fail`, ask these questions sequentially (one at a time):

1. **"What was the actual result you observed?"**
2. **"How can this be reproduced? (briefly: data, environment, steps if
   different from the test case)"**
3. **"Do you have a screenshot or log? Paste path/URL, or type `none`."**
4. **"What severity? (Critical / High / Medium / Low)"** — see
   [references/severity_guideline.md](references/severity_guideline.md).

Once collected, generate a bug report block using
[references/bug_template.md](references/bug_template.md) and append it to the
session report file.

Then ask: *"Continue executing the remaining steps of this test case?
(yes / no)"*. If `no`, mark the rest of the steps as `Blocked` with reason
"Halted after failure at step <N>".

---

## Phase 4 — End of Test Case

After the last step (or after halt/block), summarize the test case verdict:

| Test case verdict | Condition                                                   |
|-------------------|-------------------------------------------------------------|
| ✅ Passed         | All executed steps passed, none failed or blocked.           |
| ❌ Failed         | At least one step failed.                                    |
| ⛔ Blocked        | Pre-conditions not met, or all remaining steps were blocked. |
| ⚠️ Partial        | Some steps skipped but none failed.                          |

Print a one-line per-step recap, then move to the next test case (if any)
or proceed to Phase 5.

---

## Phase 5 — Session Summary

After all selected test cases finish, generate a session report at
`docs/qa-execution-YYYY-MM-DD-HHMM.md` containing:

1. **Run metadata** — date/time, tester name (ask if unknown), source file(s).
2. **Totals** — total test cases, passed, failed, blocked, partial.
3. **Step-level totals** — passed / failed / blocked / skipped.
4. **Per-test-case table** — TC-ID, Title, Priority, Verdict, # failed steps.
5. **Bug reports** — all bug blocks generated during the run, numbered.
6. **Notes** — any free-form notes captured during execution.

You may invoke the helper script:

```bash
python3 .claude/skills/manual-qa-executor/scripts/generate_summary.py <session_json>
```

Or generate the Markdown directly using the structure above.

Print the saved file path and a one-line verdict
(e.g. *"7 passed, 1 failed, 0 blocked — 1 bug filed"*).

---

## State the skill must keep during a session

The skill must hold the following state in memory for the duration of the
interactive session (use a TodoWrite list and an in-memory JSON-shaped dict):

```json
{
  "session_id": "qa-2026-05-18-1432",
  "tester": "<name or unknown>",
  "source_file": "docs/02-test-cases.md",
  "started_at": "2026-05-18T14:32:00",
  "test_cases": [
    {
      "id": "TC-001",
      "title": "...",
      "priority": "P0",
      "verdict": "Failed",
      "steps": [
        { "id": "A1", "action": "...", "expected": "...",
          "verdict": "pass", "note": null }
      ],
      "bugs": [ { "id": "BUG-001", "step": "B3", "severity": "High",
                  "actual": "...", "repro": "...", "evidence": "..." } ]
    }
  ]
}
```

The optional helper `scripts/execution_tracker.py` can persist this state to
`.claude/skills/manual-qa-executor/assets/sessions/<session_id>.json` so a
run can be resumed after interruption.

---

## Tone & Interaction Rules

- Be concise. Never lecture the tester between steps.
- Never wrap multiple steps into a single prompt. One step → one verdict.
- Never propose a verdict ("looks like this passed?"). The tester decides.
- If the tester gives an ambiguous reply ("idk", "maybe"), ask once for
  clarification, then default to `blocked` with a note.
- If the tester types `quit`, `stop`, or `exit`, finalize the session
  immediately with whatever was captured and go to Phase 5.

---

## References

- [references/testcase_format.md](references/testcase_format.md) — supported
  Markdown shapes for test case input.
- [references/bug_template.md](references/bug_template.md) — structured bug
  report format.
- [references/severity_guideline.md](references/severity_guideline.md) — how
  to choose Critical / High / Medium / Low.
- [references/execution_rules.md](references/execution_rules.md) — full
  behavioral rule set.

## Scripts (optional helpers)

- `scripts/parse_md_testcase.py` — parses a Markdown test case file into
  structured JSON.
- `scripts/execution_tracker.py` — persists/loads session state to disk.
- `scripts/generate_bug_report.py` — renders one bug record as Markdown.
- `scripts/generate_summary.py` — renders the final execution summary
  Markdown from a session JSON.

## Agents

- `agents/openai.yaml` — describes this skill as a Manual QA Assistant for
  delegation to an OpenAI-compatible agent runtime.
