# Comment Schema Reference

This document describes the shape of JSON files produced by `scripts/fetch_pr_context.sh`.
Read this file when you need to understand the fields available when processing PR data.

---

## `/tmp/pr-context/comments.json`

Array of **inline review comments** (attached to diff lines).

```json
[
  {
    "id": 123456789,
    "author": "copilot",
    "body": "Consider adding a null check here before accessing `.length`.",
    "path": "src/utils/validate.ts",
    "line": 42,
    "original_line": 42,
    "position": 5,
    "diff_hunk": "@@ -40,6 +40,8 @@ export function validateInput(data: unknown) {\n+  if (!data) return false;\n   return data.length > 0;",
    "in_reply_to_id": null,
    "created_at": "2026-05-01T10:22:00Z",
    "html_url": "https://github.com/owner/repo/pull/98#discussion_r123456789"
  }
]
```

### Key fields

| Field            | Type           | Notes                                                                  |
| ---------------- | -------------- | ---------------------------------------------------------------------- |
| `id`             | integer        | Unique comment ID — matches `databaseId` in GraphQL threads response   |
| `author`         | string         | GitHub login. `"copilot"` (case-insensitive) = Copilot suggestion      |
| `body`           | string         | The comment text. Copilot suggestions include a code block             |
| `path`           | string         | File path relative to repo root                                        |
| `line`           | integer\|null  | Line in the **new** file. `null` = PR-level feedback (no line anchor)  |
| `original_line`  | integer\|null  | Line in the **original** file                                          |
| `position`       | integer\|null  | Position in the diff hunk. `null` when outdated or PR-level            |
| `diff_hunk`      | string         | The diff context around the comment. Critical for understanding intent |
| `in_reply_to_id` | integer\|null  | If set, this is a reply in an ongoing thread — do NOT skip             |
| `created_at`     | ISO 8601       | Timestamp                                                              |

### Detecting Copilot comments

```python
is_copilot = comment["author"].lower() in ("copilot", "github-actions[bot]")
```

Copilot suggestions always contain a fenced code block in `body` with the suggested replacement.

### Detecting PR-level feedback (no anchor)

```python
is_pr_level = comment["line"] is None and comment["position"] is None
```

---

## `/tmp/pr-context/files.json`

Array of **changed files** with diff patches.

```json
[
  {
    "filename": "src/utils/validate.ts",
    "status": "modified",
    "additions": 12,
    "deletions": 3,
    "patch": "@@ -40,6 +40,8 @@ export function validateInput(data: unknown) {\n-  return data.length > 0;\n+  if (!data) return false;\n+  return data.length > 0;"
  }
]
```

| Field       | Type    | Notes                                         |
| ----------- | ------- | --------------------------------------------- |
| `filename`  | string  | Relative file path                            |
| `status`    | string  | `added`, `modified`, `deleted`, `renamed`     |
| `additions` | integer | Lines added                                   |
| `deletions` | integer | Lines removed                                 |
| `patch`     | string  | Unified diff for this file. May be `null` for binary files or very large files |

---

## `/tmp/pr-context/pr_meta.json`

Single object with PR metadata.

```json
{
  "number": 98,
  "title": "Add input validation to API handlers",
  "body": "This PR adds null checks and validation across all API entry points.",
  "branch": "feature/input-validation",
  "base": "main",
  "author": "dev-user",
  "state": "open",
  "draft": false,
  "url": "https://github.com/owner/repo/pull/98"
}
```

Use `branch` as the `ref` parameter when fetching full file content from GitHub API.

---

## `/tmp/pr-context/reviews.json`

Array of **PR reviews** (approve, request changes, comment).

```json
[
  {
    "id": 987654321,
    "author": "senior-dev",
    "state": "CHANGES_REQUESTED",
    "body": "A few things to address before this is ready.",
    "submitted_at": "2026-05-01T11:00:00Z"
  },
  {
    "id": 987654322,
    "author": "senior-dev",
    "state": "APPROVED",
    "body": "LGTM after the fixes.",
    "submitted_at": "2026-05-02T09:00:00Z"
  }
]
```

| `state` value       | Meaning                                                        |
| ------------------- | -------------------------------------------------------------- |
| `APPROVED`          | Reviewer approved — their comments can be treated as resolved  |
| `CHANGES_REQUESTED` | Reviewer wants changes — all their comments are still active   |
| `COMMENTED`         | Reviewer left comments without a formal verdict                |
| `DISMISSED`         | Review was dismissed (treat same as `COMMENTED`)               |

**Resolved detection logic:**

A comment is resolved only if the reviewer who left it has subsequently submitted an
`APPROVED` review. Match by `author` field. Do NOT rely on thread reply presence.

---

## `/tmp/pr-context/issue_comments.json`

Array of **PR body comments** (not attached to diff lines — posted in the conversation tab).

```json
[
  {
    "id": 2000000001,
    "author": "qa-engineer",
    "body": "I tested the happy path and it works. The edge case with empty arrays still needs coverage.",
    "created_at": "2026-05-01T12:00:00Z",
    "html_url": "https://github.com/owner/repo/pull/98#issuecomment-2000000001"
  }
]
```

These are included in `report` mode and `explain` mode. They are not auto-fixable (no line
reference), but may contain important context or explicit requests to the author.

---

## `/tmp/pr-context/threads.json`

Produced by the GraphQL query in Step 3.5. Array of review threads.

```json
[
  {
    "id": "RT_kwDOABCDEF4AAAAAB",
    "isResolved": false,
    "comments": {
      "nodes": [
        {
          "databaseId": 123456789,
          "path": "src/utils/validate.ts",
          "originalLine": 42
        }
      ]
    }
  }
]
```

Match `comments.nodes[0].databaseId` against `id` in `comments.json` to find the thread
for a given comment. Use the `id` field (the node ID string) in the resolve mutation.
