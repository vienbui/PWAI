#!/usr/bin/env bash
# fetch_pr_context.sh
# Usage: bash fetch_pr_context.sh <owner/repo> <pr_number>
#
# Fetches all PR context from GitHub and saves it to /tmp/pr-context/.
# Requires: gh (GitHub CLI), jq

set -euo pipefail

REPO="${1:?Usage: $0 owner/repo pr_number}"
PR_NUMBER="${2:?Usage: $0 owner/repo pr_number}"
OUT_DIR="/tmp/pr-context"

mkdir -p "$OUT_DIR"

echo "📡 Fetching PR #${PR_NUMBER} from ${REPO}..."

# ── PR metadata ───────────────────────────────────────────────────────────────
gh api "repos/${REPO}/pulls/${PR_NUMBER}" \
  --jq '{
    number:  .number,
    title:   .title,
    body:    .body,
    branch:  .head.ref,
    base:    .base.ref,
    author:  .user.login,
    state:   .state,
    draft:   .draft,
    url:     .html_url
  }' > "${OUT_DIR}/pr_meta.json"

echo "  ✅ pr_meta.json"

# ── Changed files with diffs ──────────────────────────────────────────────────
gh api "repos/${REPO}/pulls/${PR_NUMBER}/files" \
  --paginate \
  --jq '[.[] | {
    filename:    .filename,
    status:      .status,
    additions:   .additions,
    deletions:   .deletions,
    patch:       .patch
  }]' | jq -s 'add' > "${OUT_DIR}/files.json"

echo "  ✅ files.json"

# ── Review comments (inline, on diff lines) ───────────────────────────────────
gh api "repos/${REPO}/pulls/${PR_NUMBER}/comments" \
  --paginate \
  --jq '[.[] | {
    id:               .id,
    author:           .user.login,
    body:             .body,
    path:             .path,
    line:             .line,
    original_line:    .original_line,
    position:         .position,
    diff_hunk:        .diff_hunk,
    in_reply_to_id:   .in_reply_to_id,
    created_at:       .created_at,
    html_url:         .html_url
  }]' | jq -s 'add // []' > "${OUT_DIR}/comments.json"

echo "  ✅ comments.json"

# ── Issue-level (PR body) comments ───────────────────────────────────────────
gh api "repos/${REPO}/issues/${PR_NUMBER}/comments" \
  --paginate \
  --jq '[.[] | {
    id:         .id,
    author:     .user.login,
    body:       .body,
    created_at: .created_at,
    html_url:   .html_url
  }]' | jq -s 'add // []' > "${OUT_DIR}/issue_comments.json"

echo "  ✅ issue_comments.json"

# ── Reviews (for resolved/approved detection) ─────────────────────────────────
gh api "repos/${REPO}/pulls/${PR_NUMBER}/reviews" \
  --paginate \
  --jq '[.[] | {
    id:          .id,
    author:      .user.login,
    state:       .state,
    body:        .body,
    submitted_at:.submitted_at
  }]' | jq -s 'add // []' > "${OUT_DIR}/reviews.json"

echo "  ✅ reviews.json"

# ── Summary ───────────────────────────────────────────────────────────────────
COMMENT_COUNT=$(jq length "${OUT_DIR}/comments.json")
FILE_COUNT=$(jq length "${OUT_DIR}/files.json")

echo ""
echo "Done. ${COMMENT_COUNT} review comments across ${FILE_COUNT} files."
echo "Output: ${OUT_DIR}/"
