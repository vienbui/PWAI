# Branch Naming — Convention

> Rules for naming feature branches in this repo. The `create_branch.sh` script
> enforces these mechanically. This document explains *why* each rule exists so
> you can apply judgment on edge cases.

## Format

```
<type>/<short-kebab-case-description>
```

## Types

| Type    | Use for                                               | Example                          |
| ------- | ----------------------------------------------------- | -------------------------------- |
| `fix`   | Bug fixes, regressions, broken behavior               | `fix/login-timeout`              |
| `feat`  | New features, endpoints, capabilities                 | `feat/users-pagination`          |
| `chore` | Refactor, deps, tooling, docs, formatting, CI         | `chore/upgrade-eslint-9`         |
| `perf`  | Performance-only changes (no behavior change)         | `perf/batch-db-roundtrips`       |
| `test`  | Test-only changes (no production code)                | `test/checkout-edge-cases`       |

If the change spans multiple types (e.g. a feature that also touches deps),
pick the **dominant** type — the one most reviewers would scan the PR through.
Mixed PRs are fine; mixed branch names are noise.

## Description rules

- **Lowercase only.** No camelCase, no PascalCase, no SCREAMING.
- **Dashes only.** No underscores, no slashes inside the description.
- **≤ 5 words, ≤ 40 characters.** If yours is longer, your description is
  doing the job of the PR title — move detail there.
- **Drop filler words** when shortening: `the`, `a`, `for`, `to`, `with`, `of`.
- **Be specific, not generic.** `fix/bug` tells nobody what you fixed.
  `fix/login-timeout` does.

## Collision

If a branch with the same name already exists locally or on `origin`, append
`-2`, `-3`, …:

```
feat/users-pagination
feat/users-pagination-2   ← second attempt
feat/users-pagination-3   ← third attempt
```

The script handles this automatically. If you hit `-50`, you're doing something
wrong — pick a different description.

## Anti-patterns

| ❌ Don't                              | ✅ Do                            | Why                                                   |
| ------------------------------------- | -------------------------------- | ----------------------------------------------------- |
| `bugfix-login`                        | `fix/login-timeout`              | Type prefix groups branches in tooling                |
| `feat/AddUserPagination`              | `feat/users-pagination`          | Casing inconsistencies fragment tab-completion        |
| `fix/jira-1234`                       | `fix/login-timeout` (+ in body)  | Branch name should be human-readable                  |
| `feat/my-stuff`                       | `feat/users-pagination`          | Names outlive the author's local context              |
| `feat/refactor-and-add-pagination-v2` | `feat/users-pagination`          | Too long; the v2 belongs in commit history, not name  |

## Per-user prefixes

Some teams prefer `<user>/<type>/<desc>` (e.g. `vbui/feat/users-pagination`).
This skill does **not** enforce that convention by default. If your team uses
it, extend `create_branch.sh` to prepend the prefix automatically — don't
type it by hand each time.
