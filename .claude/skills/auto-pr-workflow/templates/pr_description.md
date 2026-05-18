# PR Description — Template

> Use this template exactly when generating `pr-body.md` in Phase 8.
> Replace all `<placeholders>`. Keep section order. Remove a section only if it
> would be empty AND optional (Risks is never empty — write "None known" if so).

---

## Summary

<1–3 sentences. State what the PR does and WHY in plain language. Link to the
issue/ticket if one exists. Do not paste the diff here.>

Example:
> Adds keyset pagination to the `GET /users` endpoint to fix slow list loads
> reported in ticket #4421. The default response is unchanged so existing
> clients keep working.

---

## Changes

<Bulleted list of concrete changes. Group by file or module when long.
Each bullet should be skim-readable in under 3 seconds.>

- `src/api/users.ts` — accept `?page` and `?limit` query params
- `src/api/users.dto.ts` — new `PaginatedUsersDto` response shape
- `src/api/users.test.ts` — added tests for pagination boundaries
- `src/common/pagination.ts` — extracted shared `paginate()` helper

---

## Testing

<Bulleted checklist of what was verified. Include both automated and manual
checks. If something was NOT tested but should be, list it under Risks.>

- [x] `npm run lint` — clean
- [x] `npm run test` — 142 passing, 0 failing
- [x] `npm run build` — type-check clean
- [x] Manual smoke: `curl localhost:3000/users?page=2&limit=10` returns page 2
- [x] Manual smoke: `curl localhost:3000/users` (no params) returns full list (backwards compat)

---

## Risks

<Honest assessment of what could go wrong, what's untested, what reviewers
should pay extra attention to. Write "None known" only when truly minimal —
most PRs have at least one risk.>

- **Backwards compatibility:** clients without `?page` still receive the full
  list (default behavior preserved). Verified manually but not covered by an
  automated test.
- **Large datasets:** behavior on tables with >100k rows is not load-tested in
  this PR. If we observe latency in production we may need to revisit.
- **Cursor stability:** keyset uses `id ASC`. If sort order ever changes, the
  cursor contract breaks. Documented in the DTO.

---

<!-- Optional sections — include only if applicable -->

## Screenshots

<For UI-adjacent changes. Include before/after when behavior is visible.>

## Migration / Rollout Notes

<For changes that need deploy ordering, feature flags, DB migrations, or
follow-up PRs. Include rollback steps if relevant.>

## Related

- Closes #<issue-number>
- Follow-up: <link to next PR or ticket>
- Depends on: <link to prerequisite PR>

---

🤖 Generated with [Claude Code](https://claude.com/claude-code) — Auto PR Workflow
