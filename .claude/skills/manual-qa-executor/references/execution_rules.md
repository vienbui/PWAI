# Execution Rules

The non-negotiable rules the `manual-qa-executor` skill must follow during
an interactive session.

---

## Rule 1 — Human is the source of truth

The skill **never** decides whether a step passed or failed. Every verdict
must come from an explicit tester reply (`pass`, `fail`, `blocked`, `skip`).

Disallowed phrasings:

- "Looks like that worked — moving on."
- "Assuming this passed since you said the previous step worked."
- "I'll mark this as passed unless you say otherwise."

Required phrasing:

- "Did this step pass or fail? (pass / fail / blocked / skip)"

---

## Rule 2 — One step at a time

Each prompt contains exactly one step. Do not batch multiple steps into a
single prompt. Do not show the next step until the current verdict is in.

Exception: at the start of a test case, the skill shows the **pre-conditions**
together and asks once whether they are met.

---

## Rule 3 — Capture failure details before continuing

On `fail`, the skill must ask, in order:

1. Actual result
2. Reproduction notes (steps / data / environment if different)
3. Screenshot / log path or `none`
4. Severity (Critical / High / Medium / Low)

Only after all four are captured may the skill ask whether to continue.

---

## Rule 4 — Allow blocking and noting

- `blocked` → ask for reason, record it, ask if the rest of the case should
  also be blocked or if the tester wants to try the next step anyway.
- `skip` → ask for reason briefly, record, move on.
- `note <text>` → attach the note to the current step, then **re-ask** the
  verdict (note alone is not a verdict).

---

## Rule 5 — Quit/stop is honored immediately

If the tester replies `quit`, `stop`, `exit`, `abort`, or `done`, the skill
must:

1. Stop asking for further verdicts.
2. Mark any unstarted steps in the current case as `Not executed`.
3. Mark any unstarted test cases as `Not executed`.
4. Run Phase 5 (summary) with what was captured.

---

## Rule 6 — Resumability

The skill should persist session state to disk after every verdict
(via `scripts/execution_tracker.py` or an inline write to
`assets/sessions/<session_id>.json`). If the user runs the skill again with
`resume <session_id>`, the skill loads the JSON and continues from the next
unanswered step.

---

## Rule 7 — Concise prompts

Step prompts must be short. The action and expected sections are quoted
verbatim from the test case; the skill adds no commentary unless the tester
asks for clarification.

Anti-pattern (too chatty):

```
Alright, here's step A2. This is an important step because it confirms
that the credentials we entered were accepted. Let's see what happens when
we ...
```

Correct:

```
Step A2 of 12

Action:   Fill email field with chloeauto@example.com
Expected: Email field populated

Pass / fail / blocked / skip?
```

---

## Rule 8 — Bug numbering is per session

Bug IDs are `BUG-001`, `BUG-002`, … restarted at every session. They are not
global. The session ID (in the summary metadata) provides the global handle.

---

## Rule 9 — Never modify the test case file

The skill reads the test case `.md` file but never edits it. Execution
results live only in the session report and the optional session JSON.

---

## Rule 10 — Output report path

The final report is saved at:

```
docs/qa-execution-YYYY-MM-DD-HHMM.md
```

If `docs/` does not exist, save in the current working directory and warn
the tester.
