---
name: auto-pr-workflow
description: >
  End-to-end automated Pull Request workflow for TypeScript / Node.js backend
  projects. Trigger this skill when the developer says "auto pr", "open a PR
  for these changes", "ship this", "create a PR for this task", "automate PR
  flow", or hands you a task description and asks you to take it from code to
  pull request. Performs: task analysis → branch creation → code modification
  → test/lint/build with auto-retry → conventional commit → push →
  GitHub PR (title + structured description) via `gh`.

  Do NOT trigger this skill when the user only wants explanation, manual edits
  without a PR, or PR review (use `pr-comments` for review of an existing PR).

  IMPORTANT — intake flow before executing:
  When triggered WITHOUT a task description, ask exactly:
    "🚀 Auto PR Workflow — What task should I work on?
    Task: ___"
  Wait for the user to reply with a description, then proceed.

  When triggered WITH a task description in the same message
  (e.g. "auto pr: fix the login timeout bug"), extract the task and proceed
  directly to Phase 1 — no prompt needed.
---

# Auto PR Workflow Skill

Take a coding task from natural-language description all the way to a merged-ready
GitHub Pull Request. Designed for TypeScript / Node.js backend projects with a
standard `npm run lint` / `npm run test` / `npm run build` toolchain.

---

## Quick Reference

| Phase | Step                           | Output                                    |
| ----- | ------------------------------ | ----------------------------------------- |
| 1     | Analyze task                   | Impact summary (files, modules, tests)    |
| 2     | Create branch                  | New git branch following naming rules     |
| 3     | Modify code                    | Edited files (TS strict, reuse-first)     |
| 4     | Update tests                   | New/updated test files                    |
| 5     | Run quality checks             | `lint` + `test` + `build` all green       |
| 6     | Generate commit                | Conventional Commit on branch             |
| 7     | Push branch                    | Remote tracking branch                    |
| 8     | Generate PR title + body       | `pr-title.txt` + `pr-body.md`             |
| 9     | Open PR via `gh`               | GitHub PR URL                             |

Skip switches: at Phase 5, the user may answer `skip-checks` to bypass the
quality gate (NOT recommended). At Phase 9, the user may answer `draft` to open
a draft PR instead of a ready PR.

---

## Phase 0 — Preflight

Before running anything, verify the environment is sane. Run all four checks in
parallel via shell:

```bash
command -v gh   || echo "MISSING: gh — install from https://cli.github.com"
command -v node || echo "MISSING: node — install Node.js 18+"
command -v npm  || echo "MISSING: npm — comes with Node"
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || echo "MISSING: not a git repo"
```

Also confirm GitHub auth:

```bash
gh auth status 2>&1 | head -1
```

If anything is missing, stop and tell the user exactly what to install / fix.
Do **not** proceed past Phase 0 with an incomplete environment.

If the working tree is dirty (uncommitted changes), ask:

```
⚠️ Working tree has uncommitted changes. Choose:
  1. stash — git stash, run workflow, restore at the end
  2. include — include current changes in this PR
  3. cancel — stop the workflow
Type your choice:
```

---

## Phase 1 — Analyze Task

Goal: understand impact before touching code. Without this step the rest of the
workflow is guesswork.

1. Read the task description in full.
2. Identify the **type** of task:
   - **`fix`** — bug, regression, broken behavior
   - **`feat`** — new functionality or capability
   - **`chore`** — refactor, deps, tooling, docs, CI
   - **`perf`** — performance improvement
   - **`test`** — test-only changes
3. Locate impacted code. Default to `Grep` / `Glob` over guessing. Read each
   suspected file in full — never patch code you haven't read.
4. Detect impacted **test files** by mirroring the path
   (e.g. `src/auth/login.ts` → `src/auth/login.test.ts` or
   `tests/auth/login.spec.ts`).
5. Note the **existing conventions** before writing new code:
   - TS strict settings (`tsconfig.json` `strict`, `noUncheckedIndexedAccess`)
   - Path aliases (`tsconfig.json` `paths`)
   - Test framework (`package.json` → `jest`, `vitest`, `mocha`, etc.)
   - Lint rules (`.eslintrc*`, `biome.json`)
   - Existing utility modules that should be **reused** rather than duplicated

Emit a short Impact Summary in chat:

```
📋 Task Analysis
   Type:    feat
   Summary: Add pagination support to /users endpoint
   Files:   src/api/users.ts, src/api/users.dto.ts
   Tests:   src/api/users.test.ts (existing — will extend)
   Reuse:   src/common/pagination.ts (existing util)
   Risks:   Pagination contract is public-facing; backwards compat required
```

Ask for confirmation before proceeding:

```
Proceed with this plan? (yes / refine / cancel)
```

- `yes` → Phase 2
- `refine` → take feedback, regenerate the plan
- `cancel` → stop the workflow

---

## Phase 2 — Create Branch

Naming convention (enforced strictly):

```
<type>/<kebab-case-short-description>
```

Where `<type>` is one of:

| Type    | Use for                                               |
| ------- | ----------------------------------------------------- |
| `fix`   | Bug fixes, regressions                                |
| `feat`  | New features, new endpoints, new capabilities         |
| `chore` | Refactor, deps, tooling, docs, formatting, CI         |
| `perf`  | Performance-only changes                              |
| `test`  | Test-only changes                                     |

Examples:

```
fix/login-timeout-handling
feat/users-pagination
chore/upgrade-eslint-9
perf/reduce-db-roundtrips
test/add-checkout-edge-cases
```

Rules:
- Lowercase, dashes only (no underscores, no slashes inside the description).
- Description ≤ 5 words, ≤ 40 characters.
- Strip stop-words (`a`, `the`, `for`, `to`, etc.) when shortening.
- If a branch with the same name already exists locally or remotely, append
  `-2`, `-3`, … until unique.

Run:

```bash
bash scripts/create_branch.sh <type> "<short-description>"
```

The script handles slug generation, collision avoidance, and checkout. See
[`scripts/create_branch.sh`](./scripts/create_branch.sh).

---

## Phase 3 — Modify Code

Rules — non-negotiable for backend TS projects:

1. **Follow existing architecture.** If services live in `src/services/`, put
   new services there. Mirror existing folder/file naming.
2. **TypeScript strict typing.** No `any`, no `as unknown as X`, no
   `// @ts-ignore`. Prefer `unknown` + type guards over `any`.
3. **Reuse existing utilities.** Before adding a helper, grep the repo for an
   existing one. If found, import it. If not, place the new helper in the
   most local location that makes sense (don't promote to `src/common/`
   prematurely).
4. **Don't refactor adjacent code** unless the task requires it. A bug fix is
   not a license to reformat the file.
5. **Write no comments by default.** Add a comment only when the WHY is
   non-obvious (workaround, hidden constraint, surprising behavior).
6. **No backwards-compat shims** unless the task asks for them. If renaming an
   API and there are no external callers, just rename it.

Use the `Edit` tool for targeted changes. Use `Write` only for new files.

---

## Phase 4 — Update Tests

If behavior changed, tests must change with it.

1. **Add** a test for any new behavior.
2. **Update** existing tests if the contract changed (and explain why in the
   commit body if non-obvious).
3. **Fix** failing tests caused by the change — but verify they are *legitimate*
   failures, not a sign that the implementation broke something it shouldn't
   have. If a test failure surprises you, investigate the implementation first.
4. **Match the project's test style.** Read a sibling test file before writing
   a new one. Use the same `describe` / `it` structure, the same mocking
   approach, the same fixture patterns.

Forbidden:
- `it.skip` / `xit` / `test.skip` (other than temporarily during local debug)
- Snapshot tests for anything that's not a stable serialization
- Sleep-based waits in tests (`setTimeout`)

---

## Phase 5 — Run Quality Checks

Run all three gates. Order matters — fail fast on the cheapest.

```bash
bash scripts/run_quality_checks.sh
```

Internally this runs, in order:

1. `npm run lint`
2. `npm run test`
3. `npm run build`

### Auto-fix loop

If a check fails, **attempt automatic fixes before stopping**:

| Failure        | Auto-fix attempt                                          | Max retries |
| -------------- | --------------------------------------------------------- | ----------- |
| Lint           | `npm run lint -- --fix` then re-run lint                  | 1           |
| Lint (manual)  | Read error, edit the offending line, re-run lint          | 2           |
| Test           | Read failing test output, fix code or test, re-run        | 2           |
| Build (TS)     | Read type error, fix type / import, re-run build          | 2           |

Total budget across all checks: **5 retries**. After that, surface the failure
to the user with the exact error and ask:

```
❌ <check> failed after N attempts.
  See output above.
  Options:
    1. retry — let me try again with a different approach
    2. fix-and-continue — I'll apply <specific fix>, then continue
    3. skip-checks — proceed to commit WITHOUT this gate passing (NOT recommended)
    4. cancel — stop the workflow
Type your choice:
```

Never silently skip a failing check. Never `--no-verify` a hook. Never modify
`tsconfig.json` or `.eslintrc` to make a check pass unless that is *the task*.

If `npm run <script>` is missing for a project (e.g. no `build` script), the
script will detect and skip that gate with a one-line note in chat. See
[`scripts/run_quality_checks.sh`](./scripts/run_quality_checks.sh).

---

## Phase 6 — Generate Commit

Format: **Conventional Commits**.

```
<type>(<scope>): <subject>

<body — optional but recommended for non-trivial changes>

<footer — optional, e.g. "Closes #123" or "BREAKING CHANGE: ...">
```

Rules:

- `type` matches the branch type (`fix`, `feat`, `chore`, `perf`, `test`).
- `scope` is the affected module (e.g. `auth`, `users`, `api`, `db`). Pick the
  most specific scope that's still readable. Omit scope only if changes span
  the whole repo.
- `subject`:
  - imperative mood ("add", not "added" or "adds")
  - lowercase first letter
  - no trailing period
  - ≤ 72 characters
- `body`:
  - wrap at 72 characters
  - explain the **why**, not the **what** (the diff shows the what)
  - reference issues / tickets in the footer, not the subject
- For breaking changes, add `!` after the type/scope and a `BREAKING CHANGE:`
  footer.

Examples:

```
fix(auth): handle login timeout correctly
feat(users): add pagination support
chore(deps): upgrade eslint to v9
perf(db): batch user lookups in checkout flow
test(checkout): cover discount-code edge cases
feat(api)!: rename /v1/users to /v2/users
```

Generate the commit message, **show it to the user**, and ask:

```
Commit with this message? (yes / edit / cancel)
```

- `yes` → run the commit
- `edit` → take the user's revised message
- `cancel` → leave changes staged, stop

Run:

```bash
bash scripts/commit_changes.sh "<full commit message>"
```

The script stages only the files changed in this workflow (never `git add -A`)
and creates the commit. If pre-commit hooks fail, fix the underlying issue and
create a **new** commit — never `--amend` to make the failed hook problem
disappear.

---

## Phase 7 — Push Branch

```bash
bash scripts/push_branch.sh
```

Pushes with `-u origin <branch>` to set upstream tracking. If push fails due to
a non-fast-forward (someone else pushed to the same branch — unlikely for a
fresh branch but possible on re-runs), stop and ask the user — do **not**
force-push without explicit confirmation.

---

## Phase 8 — Generate PR Title and Description

### Title rules

- Match the commit subject for single-commit PRs.
- For multi-commit PRs, summarize the overall change at the same level of
  specificity. Same length / casing / no-period rules as commit subject.
- Prefix with the conventional type+scope (e.g. `feat(users): ...`) for
  consistency with the branch and commit.

### Description template

Read [`templates/pr_description.md`](./templates/pr_description.md) for the
exact template. The four required sections:

```markdown
## Summary

<1-3 sentences. What this PR does and WHY. Link to the task / issue.>

## Changes

<Bulleted list of concrete changes. Group by file/module when long.>

- `src/api/users.ts` — added `?page` / `?limit` query params
- `src/api/users.dto.ts` — new `PaginatedUsersDto`
- `src/api/users.test.ts` — added pagination edge cases

## Testing

<Bulleted checklist of what was verified.>

- [x] `npm run lint` passes
- [x] `npm run test` — 142 passing, 0 failing
- [x] `npm run build` — type-check clean
- [x] Manual: hit `/users?page=2&limit=10` locally, got page 2

## Risks

<Honest risk assessment — what could break, what's untested, what's worth
extra scrutiny in review. Use "None known" only when truly minimal.>

- Backwards compat: previous clients without `?page` still get full list (default behavior preserved).
- Untested: behavior on extremely large datasets (>100k rows) — review with @backend if relevant.
```

Write both artifacts to disk:

- `pr-title.txt` — single line, no trailing newline
- `pr-body.md` — full markdown body

Then **show both to the user** and ask:

```
Open PR with this title + description? (yes / edit / draft / cancel)
```

- `yes` → open ready-for-review PR
- `edit` → take revisions, regenerate
- `draft` → open as draft PR (Phase 9 uses `--draft`)
- `cancel` → leave branch pushed, no PR opened

---

## Phase 9 — Create PR via GitHub CLI

```bash
bash scripts/create_pr.sh           # ready-for-review
bash scripts/create_pr.sh --draft   # draft PR
```

The script invokes:

```bash
gh pr create \
  --title "$(cat pr-title.txt)" \
  --body-file pr-body.md \
  --base "$(git rev-parse --abbrev-ref origin/HEAD | sed 's@^origin/@@')" \
  --head "$(git rev-parse --abbrev-ref HEAD)" \
  [--draft]
```

On success, capture the URL and emit the final summary (next phase).

If `gh pr create` fails, common causes — handle each:

| Error                                    | Resolution                                         |
| ---------------------------------------- | -------------------------------------------------- |
| `no commits between <base> and <head>`   | Nothing to PR. Check Phase 6 actually committed.   |
| `a pull request for branch ... already exists` | Use `gh pr view` and show the URL.            |
| `HTTP 401` / `403`                       | Run `gh auth login`. Check `repo` scope.           |
| `could not determine base`               | Pass `--base main` (or the repo's default).        |

---

## Phase 10 — Final Summary

End every run with this format:

```
🚀 Auto PR Workflow — Complete
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Branch:    feat/users-pagination
Commits:   1 (feat(users): add pagination support)
Files:     3 changed, 87 +, 12 -
Checks:    ✅ lint   ✅ test (142 passing)   ✅ build
PR:        https://github.com/owner/repo/pull/142

Next:
  • Request review: gh pr edit 142 --add-reviewer <handle>
  • Open in browser: gh pr view 142 --web
```

If working tree was stashed in Phase 0 with `stash`, restore now:

```bash
git stash pop
```

Append the AI-assist disclaimer:

```
─────────────────────────────────────────────────────────────────
⚠️  AI-Assisted Workflow — Human Verification Required
   This PR was generated by Claude and may contain mistakes.
   Review all changes before requesting reviewers or merging.
   You are responsible for the final code decisions.
─────────────────────────────────────────────────────────────────
```

---

## Error Handling & Retry Strategy

General rules:

1. **Diagnose before retrying.** Never retry a failing command in a loop without
   reading the error. If retry strategy says "max 2", that means 2 *informed*
   retries — not 2 blind ones.
2. **One root cause, one fix.** If two checks fail for related reasons, fix the
   root cause once, then re-run all checks from scratch.
3. **Never bypass.** No `--no-verify`, no `--force`, no editing config files to
   silence errors. The only allowed bypass is the explicit `skip-checks` user
   choice at Phase 5.
4. **Surface clearly.** When stopping for human input, show the *exact* error
   output, not a paraphrase.

See [`references/error_handling.md`](./references/error_handling.md) for the full
matrix of failure modes and recommended responses.

---

## Edge Cases

**EC-1 — Detached HEAD on entry:** Phase 2 detects this. Refuse to proceed; ask
the user to check out a base branch first.

**EC-2 — `package.json` missing or scripts missing:** Phase 0 detects. If
`npm run test` script doesn't exist, Phase 5 skips that gate with a warning
and continues. Same for `lint` and `build`. At least one of the three must
exist or the workflow stops.

**EC-3 — Monorepo with workspaces:** If `package.json` has `workspaces`, run
`npm run -ws` for each gate, or `npm run --workspaces --if-present <script>`.
The quality-check script handles this automatically.

**EC-4 — No GitHub remote:** Phase 0 detects no `origin` remote pointing to
GitHub. Stop and tell the user to add one before re-running.

**EC-5 — Default branch isn't `main`:** Inferred from
`git rev-parse --abbrev-ref origin/HEAD`. The `master` / `develop` / `trunk`
naming is supported automatically. No code change needed.

**EC-6 — Pre-existing PR for the same branch:** `gh pr create` returns an
"already exists" error. The script catches this and shows the existing PR URL
instead of failing.

**EC-7 — Task description is too vague to plan:** During Phase 1, if the model
cannot identify impacted files, ask for clarification rather than guessing.

**EC-8 — Test failure is in unrelated code:** If `npm run test` fails on a test
file the workflow did not touch, surface the failure to the user. Do not
"fix" pre-existing failures silently — they may be intentional / flaky / in
someone else's PR.

---

## Files in This Skill

- [`scripts/create_branch.sh`](./scripts/create_branch.sh) — slug + create + checkout
- [`scripts/run_quality_checks.sh`](./scripts/run_quality_checks.sh) — lint + test + build with skip detection
- [`scripts/commit_changes.sh`](./scripts/commit_changes.sh) — staged commit with safety checks
- [`scripts/push_branch.sh`](./scripts/push_branch.sh) — push with upstream tracking
- [`scripts/create_pr.sh`](./scripts/create_pr.sh) — `gh pr create` wrapper with error handling
- [`templates/pr_description.md`](./templates/pr_description.md) — the PR body template
- [`references/branch_naming.md`](./references/branch_naming.md) — full naming spec + examples
- [`references/commit_conventions.md`](./references/commit_conventions.md) — Conventional Commit spec applied to this repo
- [`references/pr_title_rules.md`](./references/pr_title_rules.md) — title formatting rules
- [`references/error_handling.md`](./references/error_handling.md) — failure-mode → response matrix
- [`references/example_prompts.md`](./references/example_prompts.md) — example user prompts that trigger this skill
- [`agents/openai.yaml`](./agents/openai.yaml) — agent profile for portability across runtimes

---

## Example Prompts That Trigger This Skill

```
auto pr: fix the bug where login times out after 30s but the error is generic
ship this: add a /users?page=N&limit=M pagination endpoint to the users API
auto pr — refactor the discount calculator into its own service
open a PR for: upgrade eslint to v9 and fix the resulting warnings
auto pr: the checkout test for percentage discounts is failing in CI, fix it
```

See [`references/example_prompts.md`](./references/example_prompts.md) for more.
