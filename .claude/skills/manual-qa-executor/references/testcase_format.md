# Supported Test Case Markdown Formats

The `manual-qa-executor` skill accepts two Markdown layouts. The parser
auto-detects which layout is used.

---

## Format A — Simple heading layout

Best for lightweight smoke tests and ad-hoc cases.

```markdown
# TC001 - Login successfully

## Preconditions

- User account exists
- Application is reachable at <URL>

## Test Steps

| Step | Action | Expected |
|------|--------|----------|
| 1 | Open login page | Login page displayed |
| 2 | Enter valid credentials | Credentials accepted |
| 3 | Click Login | Dashboard displayed |

## Priority

High
```

Rules:

- The H1 line must begin with a TC-ID (e.g. `TC001`, `TC-001`, `TC_001`)
  followed by `-` or `—` and a title.
- Sections `Preconditions`, `Test Steps`, and `Priority` are recognized
  case-insensitively.
- The `Test Steps` table must contain at least the columns: Step / Action
  / Expected (header names may vary, e.g. "Expected Result").
- Multiple test cases per file are allowed: separate them by `---` or by
  a new `# TC…` heading.

---

## Format B — Phased layout (this project's convention)

Used by `docs/NN-test-cases.md` in this project.

```markdown
## TC-001 — <Title>

**Priority:** P0 (Critical)
**Type:** End-to-End · Regression
**Automation:** ⚙️ `tests/<file>.spec.ts`

### Pre-conditions
- <pre-condition 1>
- <pre-condition 2>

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
```

Rules:

- Each test case starts with `## TC-NNN — <Title>` (H2).
- `**Priority:**` line is required; values normalized to P0/P1/P2.
- Pre-conditions live under `### Pre-conditions`.
- Steps live in tables under `#### Phase X — <Name>` headings. Phases
  are concatenated in order; step IDs are preserved (A1, A2, B1, …).
- `### Assertions` blocks are read as additional check-points and shown
  to the tester after the last step of the case.

---

## Field extraction

| Field         | Source                                                          |
|---------------|-----------------------------------------------------------------|
| `id`          | Regex `TC[-_]?\d+` on the test case heading.                    |
| `title`       | Heading text after the ID and separator.                        |
| `priority`    | Value following `**Priority:**` (Format B) or `## Priority` (A).|
| `preconditions` | Bullet list under `Pre-conditions` / `Preconditions`.         |
| `steps`       | Rows of all step tables, in order of appearance.                |
| `assertions`  | Rows of the `### Assertions` table (Format B only).             |

Each step row produces:

```json
{
  "id": "A1",            // first column
  "action": "...",       // second column
  "expected": "...",     // third column
  "phase": "Phase A — Login"   // present for Format B
}
```

---

## Fallback for compact test cases

If a case has neither `#### Phase X` sub-headings nor a `### Test Steps`
section, the parser will accept any pipe table inside the case whose first
header column starts with `Step`. This supports compact cases such as:

```markdown
## TC-002 — Login with Invalid Credentials
**Priority:** P1 · **Type:** Negative

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1    | ...    | ...             |
```

In this layout the inline `**Priority:** P1 · **Type:** ...` line is
recognized; the parser splits on `·`, `|`, double-space, or the next `**`
and takes only the first token (e.g. `P1`).

---

## Things the parser ignores

- Inline images, HTML, code fences inside table cells (kept as raw text).
- Trailing legend/summary tables that are not under a recognized heading.
- Emoji decoration in headings is stripped before regex matching.
