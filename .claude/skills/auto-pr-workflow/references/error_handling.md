# Error Handling & Retry Strategy

> Reference for how the auto-pr-workflow skill responds to failures at each phase.

## Principles

1. **Diagnose before retrying.** Read the error. Form a hypothesis. Then retry.
   Blind retries waste time and mask real problems.
2. **One root cause, one fix.** Fix the cause, not the symptoms in three
   different files.
3. **Never silently bypass.** No `--no-verify`, no `--force`, no editing
   `tsconfig.json` to silence type errors. The only allowed bypass is the
   explicit user `skip-checks` choice in Phase 5.
4. **Surface raw output.** When stopping for human input, paste the *actual*
   error, not a paraphrase. The model's summary can be wrong.

## Retry budget

Total retries across all quality-check failures: **5**. Per-failure limits:

| Failure        | Auto-fix attempt                                          | Max retries |
| -------------- | --------------------------------------------------------- | ----------- |
| Lint           | `npm run lint -- --fix` then re-run lint                  | 1           |
| Lint (manual)  | Read error, edit the offending line, re-run lint          | 2           |
| Test           | Read failing test output, fix code or test, re-run        | 2           |
| Build (TS)     | Read type error, fix type / import, re-run build          | 2           |

When the budget is exhausted, stop and ask the user.

## Failure matrix

### Phase 0 — Preflight

| Symptom                                 | Response                                                |
| --------------------------------------- | ------------------------------------------------------- |
| `gh` missing                            | Tell user: install from https://cli.github.com          |
| `gh auth status` reports unauthenticated| Tell user to run `gh auth login`. Stop.                 |
| Not a git repo                          | Stop. Offer to `git init` only if explicitly requested. |
| No `origin` remote                      | Stop. Tell user to `git remote add origin <url>`.       |
| Dirty working tree                      | Prompt user: stash / include / cancel.                  |

### Phase 1 — Analyze Task

| Symptom                              | Response                                              |
| ------------------------------------ | ----------------------------------------------------- |
| Task description too vague           | Ask one clarifying question. Don't guess.             |
| Cannot find any impacted files       | Ask the user to point to a starting file or module.   |
| Conflicting interpretations          | Present both, ask user to choose. Don't pick silently.|

### Phase 2 — Create Branch

| Symptom                              | Response                                              |
| ------------------------------------ | ----------------------------------------------------- |
| Detached HEAD                        | Script refuses with exit 2. Tell user to check out a base branch. |
| Slug collides with existing branch   | Script auto-suffixes `-2`, `-3`. No user action.      |
| Slug is empty after sanitization     | Script exits 2. Ask user for a new description.       |

### Phase 3 — Modify Code

| Symptom                              | Response                                              |
| ------------------------------------ | ----------------------------------------------------- |
| Edit fails (string not found)        | Re-read the file. The model's mental cache is stale.  |
| Touching files outside the analysis  | Stop. Ask user — scope creep.                         |
| Need a new dependency                | Stop. Confirm with user before `npm install`.         |

### Phase 5 — Quality Checks

| Failure mode                          | Auto-fix attempt                                                  |
| ------------------------------------- | ----------------------------------------------------------------- |
| `eslint` formatting/style errors      | `npm run lint -- --fix` once, then re-run                          |
| `eslint` semantic errors (unused var) | Read the rule, edit the line, re-run                              |
| `tsc` type errors                     | Read the error, fix the type. Do NOT add `any` or `@ts-ignore`.   |
| `jest`/`vitest` assertion failures    | Read failing assertion, decide: code bug vs. stale test, then fix |
| Test timeout                          | Investigate — likely a hung promise or missing mock. Don't `--timeout=99999`. |
| Missing `npm run <script>`            | Skip that gate with a one-line warning. Continue with others.     |
| Pre-existing unrelated failure        | Surface to user. Do not auto-fix code you didn't touch.           |

### Phase 6 — Commit

| Symptom                              | Response                                              |
| ------------------------------------ | ----------------------------------------------------- |
| Pre-commit hook fails                | Read the hook output. Fix the underlying issue. Stage the fix. Create a **NEW** commit (never `--amend`). |
| Nothing staged                       | Stop. Likely Phase 3 didn't actually write changes.   |
| Secret file in staged set            | Script refuses (exit 2). Tell user to handle manually. |

### Phase 7 — Push

| Symptom                              | Response                                              |
| ------------------------------------ | ----------------------------------------------------- |
| Pushing to protected branch          | Script refuses (exit 2). Bug in workflow if hit.      |
| Non-fast-forward                     | Stop (exit 3). Ask user — likely needs `git pull --rebase` or `--force-with-lease` with explicit confirmation. |
| Network failure                      | Retry once. If it fails again, stop and surface.      |

### Phase 9 — Create PR

| `gh pr create` error                       | Resolution                                          |
| ------------------------------------------ | --------------------------------------------------- |
| `no commits between <base> and <head>`     | Branch has no new commits. Check Phase 6 actually committed. |
| `a pull request for branch ... already exists` | Script catches (exit 3) and prints the existing URL. |
| `HTTP 401` / `403`                         | Re-auth: `gh auth login`. Check `repo` scope.       |
| `could not determine base`                 | Pass `--base main` explicitly. Verify `origin/HEAD` is set. |
| Body file rejected                         | Likely contains a stray `<!-- gh:close -->` token or oversized. Trim. |

## When to stop and ask

Stop and surface to the user when:

- A quality check fails after the per-failure retry budget is exhausted.
- A test failure is in code the workflow did not touch.
- A fix would require disabling a check, bypassing a hook, or modifying config.
- The model is uncertain whether a change is in-scope.
- Two consecutive retries fail with the same root cause.

When in doubt: **stop and ask**. The user reading a clear failure report is
faster and safer than the model thrashing through speculative fixes.
