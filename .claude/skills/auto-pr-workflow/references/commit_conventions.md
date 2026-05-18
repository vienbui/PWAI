# Commit Conventions — Conventional Commits applied to this repo

> Based on [Conventional Commits 1.0.0](https://www.conventionalcommits.org/),
> with project-specific guidance.

## Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

- **Subject line** is mandatory. Everything else is optional but recommended
  for non-trivial changes.
- **One blank line** between subject, body, and footer.

## Allowed types

| Type     | Use for                                              |
| -------- | ---------------------------------------------------- |
| `fix`    | Bug fix                                              |
| `feat`   | New feature                                          |
| `chore`  | Tooling, deps, formatting, internal config           |
| `perf`   | Performance improvement (no API change)              |
| `test`   | Test-only changes                                    |
| `refactor` | Code restructure with no behavior change           |
| `docs`   | Documentation only                                   |
| `build`  | Build system or external deps                        |
| `ci`     | CI configuration                                     |
| `revert` | Revert a previous commit                             |

The auto-pr-workflow skill primarily uses `fix`, `feat`, `chore`, `perf`, `test`.
The others are valid if you reach for them — they just aren't part of the
default branch-name mapping.

## Scope

The affected module, package, or feature area. Examples:

- `auth`, `users`, `checkout`, `payments` — feature areas
- `api`, `db`, `ws`, `queue` — infra layers
- `deps` — dependency bumps
- `ci` — CI changes (often paired with type `ci` or `chore`)

Rules:

- Pick the **most specific** scope that's still readable. `auth` beats `app`.
- Omit scope entirely if the change spans the whole repo (rare).
- **No spaces**, lowercase, no slashes. One word ideal, hyphenated if needed.

## Subject

- **Imperative mood.** "add", "fix", "rename" — not "added", "adds", "adding".
  Mental check: the subject completes the sentence "*This commit will…*".
- **Lowercase** first letter (after the `: `).
- **No trailing period.**
- **≤ 72 characters** total subject line (including `type(scope): `).
- **Concrete**, not generic. "fix(auth): handle login timeout" beats
  "fix(auth): fix bug".

## Body

- Wrap at **72 characters per line** (readers, `git log`, email clients).
- Explain **why**, not what. The diff already shows what changed.
- Mention surprising context, design tradeoffs, or constraints a future
  reviewer would want.
- Reference tickets in the **footer**, not the body.

## Footer

Common footers:

```
Closes #1234
Fixes #1234
Refs #1234, #5678
BREAKING CHANGE: <description of incompatibility and migration path>
Co-Authored-By: Name <email@example.com>
```

For breaking changes, **also** add `!` after the type/scope in the subject:

```
feat(api)!: rename /v1/users to /v2/users

BREAKING CHANGE: /v1/users is removed. Clients must migrate to /v2/users
which uses keyset pagination instead of offset.
```

## Examples

```
fix(auth): handle login timeout correctly
```

```
feat(users): add pagination support

Adds optional ?page and ?limit query params to GET /users. Default
behavior is unchanged — when both are absent the full list is returned,
preserving compat with existing clients.

The cursor uses keyset on id ASC; documented in PaginatedUsersDto.

Closes #4421
```

```
chore(deps): upgrade eslint to v9

The flat config migration also required updating a handful of legacy
rule names; see eslint.config.mjs.
```

```
perf(db): batch user lookups in checkout flow

Reduces per-checkout round-trips from O(n) to O(1) by replacing the
loop in CheckoutService.resolveUsers with a single findManyByIds call.

Measured: 380ms → 28ms on a 25-item cart in staging.

Refs #5102
```

## Anti-patterns

| ❌                                  | ✅                                                  |
| ----------------------------------- | --------------------------------------------------- |
| `fix: bug`                          | `fix(auth): handle login timeout correctly`         |
| `Fixed the thing.`                  | `fix(api): return 400 on missing id`                |
| `WIP`                               | (squash or rewrite before pushing)                  |
| `feat: stuff and things`            | one commit per logical change, each with a subject  |
| `feat(auth):  Add login` (caps + double space) | `feat(auth): add login`                  |
