# PR Title — Rules

## Format

Same as the Conventional Commit subject:

```
<type>(<scope>): <subject>
```

## When the PR has one commit

PR title = commit subject. They serve the same purpose; mismatched ones rot
quickly.

## When the PR has multiple commits

Summarize the dominant change at the same level of specificity as a single
commit subject. Don't list every commit. Don't bullet-point the title. Don't
cram detail into the title that belongs in the body.

**Examples — multi-commit PRs:**

```
feat(users): add pagination + filter support
chore(auth): refactor middleware and bump express
fix(checkout): correct rounding + add regression tests
```

Note the use of `+` to connect at most two themes. Three or more themes is a
sign the PR should be split.

## Length

- **≤ 72 characters** preferred (matches commit subject).
- **≤ 100 characters** hard cap. GitHub will visually truncate beyond this in
  several views.

## Casing & punctuation

- Lowercase first letter (after `type(scope): `).
- No trailing period.
- No leading emoji unless your repo's convention requires it (this skill
  doesn't add any).

## What to avoid

- **Ticket IDs in the title.** Put them in the body — `Closes #1234`. They
  add noise without adding searchability inside GitHub.
- **Implementation detail.** Title says *what the PR does for users*, not
  *how it does it internally*.
  - ❌ `feat(users): replace listUsersV1 with paginated DAL call`
  - ✅ `feat(users): add pagination support`
- **Hedging language.** No "small", "minor", "quick", "draft of". If it's a
  draft, open as draft — don't hedge in the title.
- **Apologetic language.** "sorry, another auth fix" — strip.

## Title and PR body relationship

| Title says         | Body explains                                     |
| ------------------ | ------------------------------------------------- |
| WHAT changed       | WHY it changed                                    |
| At a glance        | In detail                                         |
| Scannable in a list| Readable when opened                              |

If reviewers can pick which PR to open from the title alone, you wrote a good
title. If they have to open three to know which is yours, the titles are
too generic.
