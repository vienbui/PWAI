---
name: pr-comments
description: >
  AI-powered GitHub PR comment processor. Trigger this skill when a developer
  says "fix Copilot comments", "address PR feedback", "address review comments",
  "pr-comments", or provides a GitHub PR URL or PR number with intent to act on
  existing review comments. Do NOT trigger on generic "review my code" requests
  where no PR exists yet — those are casual code review, not this skill.

  IMPORTANT — intake flow before executing:
  When triggered WITHOUT a PR number in the message, ask exactly:
    "🔍 PR Comments — Enter the PR number you'd like to process:
    PR #: ___"
  Wait for the user to reply with a number (e.g. 141), then proceed with the full
  review workflow using that PR number.

  When triggered WITH a PR number already in the message (e.g. "pr 141 please
  review", "review PR #78", "pull/141"), extract the number and proceed directly
  with the full review workflow — no prompt needed.
---

# Code Review Skill

Pulls GitHub PR comments (Copilot + human reviewers), reads the diff for full
code context, categorizes feedback, and acts in one of five modes chosen by the
user each run.

---

## Quick Reference

| Mode      | What it does                                    | Output                      |
| --------- | ----------------------------------------------- | --------------------------- |
| `fix`     | Apply patches to local files                    | Edited files + summary      |
| `explain` | Annotate every comment with context             | Inline explanations in chat |
| `report`  | Full markdown review report                     | `review-report.md`          |
| `reply`   | Post a GitHub comment summarizing actions taken | GitHub PR comment           |
| `all`     | Run fix + explain + report + reply together     | All of the above            |

Modes can be **combined** (e.g. `fix` + `reply`, or `report` + `explain`).

---

## Phase 0 — PR Number Intake

The PR number is resolved BEFORE the skill runs its review logic. Two cases:

**Case A — PR number already provided** (in the original trigger message):

- Extract it silently. Show a one-line acknowledgement, then go straight to Phase 2:
  ```
  ✅ PR #<N> — got it. Let's set up the review.
  ```
- Accepted formats:
  - Plain number: `98`, `#98`
  - With prefix: `PR 98`, `pull/98`
  - Full GitHub URL: `https://github.com/axon-rto/e2e-platform/pull/98` — extract the number after `/pull/`
  - URL with suffix: `.../pull/98/files`, `.../pull/98/commits` — still extract `98`

**Case B — No PR number in the trigger message** (e.g. "/pr-review", "review my PR"):

- The skill description already prompted the user for the PR number as part of the
  intake conversation. The user's reply (e.g. "141") IS the PR number.
- Accept it, confirm, and go to Phase 2:
  ```
  ✅ PR #141 — got it. Let's set up the review.
  ```
- If the user's reply is not a valid integer, ask once more:
  ```
  Please enter just the PR number (e.g. 141):
  PR #: ___
  ```

Do not re-ask for the PR number once it has been provided in either case.

---

## Configuration

```
DEFAULT_REPO = axon-rto/e2e-platform
```

This value is the fallback when no repo can be inferred. To change the default for your team,
update the `DEFAULT_REPO` line above.

---

## Phase 1 — Repo Resolution

Resolve the target repo using this priority order — stop at the first match:

1. **Explicit in message** — user typed `owner/repo` or a full GitHub URL → extract and use it.
2. **Detected from local git** — run `git remote get-url origin` and parse `owner/repo` from the output.
3. **Extracted from PR URL** — if the PR number came from a full URL like
   `https://github.com/owner/repo/pull/98`, extract `owner/repo` from the URL.
4. **Default** — fall back to `DEFAULT_REPO` defined above. Tell the user which repo is being used:
   ```
   Using default repo: axon-rto/e2e-platform
   (Pass a different repo as owner/repo to override.)
   ```

No prompt needed in cases 1–3. Only case 4 surfaces the repo name to the user. Skip directly to Phase 2 once resolved.

---

## Phase 2 — Choose Mode

Before showing the widget, add this one-line context note in chat:

> `fix` and `reply` require write access (local repo files and GitHub respectively). `report` and `explain` are safe in any environment.

Use the `AskUserQuestion` tool to present a clickable selection widget. Do NOT type out a numbered list — render the widget instead.

Call `AskUserQuestion` with:

- question: "⚙️ Step 1 of 2 — What would you like to do with PR #<N>?"
- header: "Mode"
- multiSelect: true
- options:
  - label "fix", description "Auto-apply fixable comments to local files"
  - label "explain", description "Annotate every comment with context and risk"
  - label "report", description "Generate a full markdown review report"
  - label "reply", description "Post a summary comment back to the PR on GitHub"
  - label "all", description "Run all four modes together"

Wait for the user to click their selection(s). Parse the result:

- If "all" is selected (alone or combined): expand to `fix + explain + report + reply`
- Otherwise: use whichever options were selected as the active mode(s)

---

## Phase 3 — Fix Output Method (only if mode includes `fix`)

If mode includes `fix`, use the `AskUserQuestion` tool:

- question: "📝 Step 2 of 2 — How should fixes be applied?"
- header: "Output"
- multiSelect: false
- options:
  - label "edit", description "Apply changes directly to local files"
  - label "patch", description "Write a unified diff file (git apply pr-fixes.patch)"
  - label "chat-only", description "Show corrected code inline, copy manually"

Wait for the user to click their selection before proceeding.

If mode does NOT include `fix`, skip this step entirely and proceed directly to execution.

---

## Confirmation Before Running

Once all inputs are collected, show a plain-text confirmation summary in chat:

```
✅ Ready to run
  PR:     #<number>
  Repo:   <resolved_repo>
  Mode:   <mode(s)>
  Output: <output method, or N/A>
```

Then use `AskUserQuestion`:
- question: "Start the review?"
- header: "Confirm"
- multiSelect: false
- options:
  - label "▶ Run review", description "Proceed with the review"
  - label "✕ Cancel", description "Abort — nothing will be changed"

If the user selects **"▶ Run review"** → proceed immediately to Step 1.
If the user selects **"✕ Cancel"** → stop and say "Review cancelled. Run /pr-comments to start again."

---

## Step 1 — Fetch PR Context

**Before running the script**, verify required tools are present:

```bash
command -v gh  || echo "MISSING: gh — install from https://cli.github.com"
command -v jq  || echo "MISSING: jq — brew install jq  OR  sudo apt-get install jq"
```

If either tool is missing, stop immediately and tell the user which tool to install.
Do NOT run the fetch script — it exits silently and leaves /tmp/pr-context/ empty.

Once both tools are confirmed present, run:

```bash
bash scripts/fetch_pr_context.sh <resolved_repo> <pr_number>
```

This produces JSON files in `/tmp/pr-context/`:

- `comments.json` — all review comments with body, path, line, author
- `files.json` — changed files with patch diffs
- `pr_meta.json` — PR title, description, branch, author

Read the `references/comment_schema.md` file to understand the shape of these JSON files.

**Also read the actual local source files** referenced in `files.json` before forming any fixes.
Never fix code you haven't read.

**If local files are not on disk**, fetch the full file content directly from GitHub:

```bash
gh api "repos/<resolved_repo>/contents/<filepath>?ref=<branch>" \
  --jq '.content' | base64 -d > /tmp/pr-context/file_<safe_name>.txt
```

Use `pr_meta.json`'s `branch` field as the ref.

---

## Step 2 — Categorize Comments

For each comment in `comments.json`, classify it:

| Category                | Signal                                                                          | Action                                        |
| ----------------------- | ------------------------------------------------------------------------------- | --------------------------------------------- |
| 🤖 **Auto-fixable**     | Copilot suggestion, clear instruction ("rename X to Y", "add null check")       | Safe to apply in `fix` mode                   |
| 💬 **Needs discussion** | Architectural opinions, ambiguous requests, "consider using X"                  | Surface in `explain`/`report`, skip auto-fix  |
| ❓ **Question**         | Comment is a question to the author                                             | Include in `report`, flag for author          |
| 🔁 **In progress**      | Comment has `in_reply_to_id != null` — part of an active thread                 | Include in report, do NOT skip                |
| ✅ **Resolved**         | Comment's review has `state: "APPROVED"` in `reviews.json`                      | Skip entirely                                 |

**Important:** The only reliable resolved signal is `state: "APPROVED"` in `reviews.json`.
Do NOT skip a comment just because the PR author replied — that means they are discussing it.

Group comments by file and line number so fixes are applied in the right place.

---

## Step 3 — Execute Mode(s)

### MODE: `fix`

1. For every **Auto-fixable** comment, generate the corrected code.
2. Apply using the output method chosen in Phase 3:
   - **`edit`** → apply changes directly to local files using str_replace
   - **`patch`** → write a unified diff to `pr-fixes.patch`
   - **`chat-only`** → show corrected code blocks inline
3. After applying, list every change:
   ```
   ✅ [file:line] <comment summary> → <what was changed>
   ⏭️  [file:line] <comment summary> → skipped (needs discussion)
   ```

### MODE: `explain`

For every comment (all categories), write an annotation:

```
📍 file.ts:42 — @copilot
   Comment: "Consider adding input validation here"
   Context: This function receives user input and passes directly to DB query.
            Without validation, it's vulnerable to injection.
   Suggested fix: [code snippet]
   Effort: Low | Risk if ignored: High
```

### MODE: `report`

Generate a structured `review-report.md`. Read `references/report_template.md` for the exact
template to use.

**Priority ordering** — rank every finding by severity:

- 🔴 `CRITICAL` — crash, data loss, security hole, or blocks merge
- 🟠 `HIGH` — likely bug or significant risk
- 🟡 `MEDIUM` — code quality or minor functional concern
- 🟢 `LOW` — style, naming, optional improvement

List in order: CRITICAL → HIGH → MEDIUM → LOW.

**Blocker callout** — if any finding is CRITICAL or HIGH, add at the top:

```
> 🚨 **This PR has N critical/high issue(s) that may cause bugs or block merge.**
```

### MODE: `reply`

Before posting, show the full draft reply in chat for review. Then use `AskUserQuestion`:
- question: "Post this comment to GitHub PR #<N>?"
- options: "▶ Post comment" / "✕ Cancel"

If confirmed, run:
```bash
gh pr comment <pr_number> --repo <resolved_repo> --body "$(cat /tmp/pr-review-reply.md)"
```

If cancelled → tell the user the draft is at `/tmp/pr-review-reply.md` to edit manually.

### MODE: `all`

Run in sequence: `fix` → `explain` → `report` → `reply`.

---

## Step 3.5 — Resolve Addressed Threads

Runs automatically after `fix` mode. Skip if mode does not include `fix`.

Fetch thread IDs via GraphQL and resolve threads for every auto-fixed comment.
See the thread resolution logic at the bottom of this file.

Rules:

| Category                                           | Thread action       |
| -------------------------------------------------- | ------------------- |
| 🤖 Auto-fixable — applied                          | ✅ Resolve          |
| 🤖 Auto-fixable — skipped (`chat-only`)            | Leave open          |
| 💬 Needs discussion                                | Leave open          |
| ❓ Question / ⚠️ Conflict                         | Leave open          |
| ✅ Already resolved                                | Skip                |

If GraphQL call fails (missing scope), warn but do not abort. Fixes already applied.

---

## Step 4 — Output Summary

End every run with this summary format:

```
PR #<N> — Review Complete
━━━━━━━━━━━━━━━━━━━━━━━━━
🤖 Auto-fixable:     4 comments → 4 applied / 0 skipped
💬 Needs discussion: 2 comments → listed in report
❓ Questions:        1 comment  → flagged for author
✅ Already resolved: 3 comments → skipped

Files changed:  src/api/handler.ts, src/utils/validate.ts
Mode(s) run:    fix + report
Output:         pr-fixes.patch
                📄 review-report.md
```

Append this disclaimer after every summary:

```
─────────────────────────────────────────────────────────────────
⚠️  AI-Assisted Review — Human Verification Required
   This report was generated by Claude and may contain mistakes.
   Please review all suggested changes carefully before applying.
   You are responsible for the final code decisions.
─────────────────────────────────────────────────────────────────
```

---

## Edge Cases

**EC-1 — No comments:** Tell the user, then offer to run a proactive diff review and produce a
"Proactive Review" report (same format, but sourced from the diff rather than reviewer comments).

**EC-2 — Local files not accessible:** Detect early with `git rev-parse`. If not in a repo,
silently fall back to `patch` output. Fallback chain: `edit` → `patch` → `chat-only`.

**EC-3 — gh CLI not authenticated:** Stop immediately. Show exact `gh auth login` commands.
Check scopes with `gh auth status` — `repo` scope is required.

**EC-4 — Copilot comment with no line reference:** Classify as PR-level feedback. Include in
a dedicated "PR-Level Copilot Feedback" section in the report. Count separately in summary.

**EC-5 — Conflicting suggestions:** Do NOT auto-fix either. Mark as `⚠️ CONFLICT`. Add a
"Conflicts" section at the top of the report showing both options side by side with a
recommendation to discuss in the PR thread.

**EC-6 — GitHub API rate limit:** Stop `gh api` calls immediately. Show reset time. Offer
"Continue with diff only" (use patch diffs from `files.json`) or "Wait and retry".

---

## Thread Resolution (GraphQL)

Fetch thread IDs:
```bash
OWNER=$(echo <resolved_repo> | cut -d/ -f1)
REPO=$(echo <resolved_repo> | cut -d/ -f2)
gh api graphql -f query='
query($owner: String!, $repo: String!, $number: Int!) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      reviewThreads(first: 100) {
        nodes { id isResolved comments(first: 1) { nodes { databaseId path originalLine } } }
      }
    }
  }
}' -f owner="$OWNER" -f repo="$REPO" -F number=<pr_number> \
  --jq '.data.repository.pullRequest.reviewThreads.nodes' > /tmp/pr-context/threads.json
```

Resolve a thread:
```bash
gh api graphql -f query='
mutation($threadId: ID!) {
  resolveReviewThread(input: {threadId: $threadId}) { thread { id isResolved } }
}' -f threadId="<thread_node_id>"
```

---

## Files in This Skill

- `scripts/fetch_pr_context.sh` — All `gh api` calls; saves JSON to `/tmp/pr-context/`
- `scripts/apply_patch.py` — Applies Claude-generated patches safely with dry-run option
- `references/report_template.md` — Exact template for `report` mode output
- `references/comment_schema.md` — Shape of `gh api` response fields used by this skill
