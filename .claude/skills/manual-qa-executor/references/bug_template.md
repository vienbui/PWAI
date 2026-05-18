# Bug Report Template

Render exactly this Markdown block for every failed step. One bug per failure
unless the tester explicitly groups them.

```markdown
### BUG-<NNN> — <Short, action-oriented title>

| Field            | Value                                        |
|------------------|----------------------------------------------|
| **Test Case**    | TC-XXX — <test case title>                   |
| **Failed Step**  | <step id> (<phase if any>)                   |
| **Priority**     | <test case priority, e.g. P0>                |
| **Severity**     | Critical / High / Medium / Low               |
| **Reported by**  | <tester name>                                |
| **Reported on**  | YYYY-MM-DD HH:MM                             |
| **Environment**  | <URL / browser / OS / build, if known>       |

#### Steps to Reproduce
1. <Repro step 1>
2. <Repro step 2>
3. <Repro step 3>

#### Expected Result
<verbatim "Expected Result" from the test case step>

#### Actual Result
<what the tester observed — verbatim from the failure prompt>

#### Evidence
- Screenshot: <path or URL, or "none">
- Log: <path or URL, or "none">

#### Notes
<any extra context the tester provided; otherwise omit this section>
```

---

## Numbering

- Bug IDs are scoped to the **session**, not global. The first failure of the
  session is `BUG-001`, the next is `BUG-002`, etc.
- A bug ID is assigned at the moment of failure capture. It does not change
  if the tester later re-runs the case.

## Title guidance

A good bug title is:

- An imperative statement of the problem ("Login button does not submit form")
- Under 80 characters
- Specific (not "Login broken")

Avoid:

- Vague titles ("Issue with login")
- Multi-sentence titles
- Embedded reproduction steps
