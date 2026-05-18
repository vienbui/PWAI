#!/usr/bin/env bash
# create_pr.sh
# Usage:
#   bash create_pr.sh              # ready-for-review PR
#   bash create_pr.sh --draft      # draft PR
#
# Reads pr-title.txt and pr-body.md from the current working directory and
# opens a PR against the repo's default branch via `gh`.
#
# Exits:
#   0  — PR created (URL printed on last line)
#   2  — preflight/missing-file/auth problems
#   3  — PR already exists for this branch (URL printed)

set -euo pipefail

DRAFT_FLAG=""
if [[ "${1:-}" == "--draft" ]]; then
  DRAFT_FLAG="--draft"
fi

# Preflight
command -v gh >/dev/null 2>&1 || { echo "❌ gh not installed"; exit 2; }
if ! gh auth status >/dev/null 2>&1; then
  echo "❌ gh not authenticated. Run: gh auth login"
  exit 2
fi

[[ -f pr-title.txt ]] || { echo "❌ pr-title.txt not found in $(pwd)"; exit 2; }
[[ -f pr-body.md  ]] || { echo "❌ pr-body.md not found in $(pwd)";  exit 2; }

TITLE=$(head -n1 pr-title.txt)
if [[ -z "$TITLE" ]]; then
  echo "❌ pr-title.txt is empty."
  exit 2
fi
if [[ ${#TITLE} -gt 100 ]]; then
  echo "⚠️  PR title is ${#TITLE} chars (>100). Consider shortening."
fi

BRANCH=$(git rev-parse --abbrev-ref HEAD)

# Detect default branch — strip "origin/" prefix
BASE=$(git rev-parse --abbrev-ref origin/HEAD 2>/dev/null | sed 's|^origin/||' || true)
if [[ -z "$BASE" ]]; then
  # Fallback: ask gh
  BASE=$(gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name' 2>/dev/null || echo "main")
fi

# Check for an existing PR for this branch
EXISTING=$(gh pr list --head "$BRANCH" --json url --jq '.[0].url' 2>/dev/null || true)
if [[ -n "$EXISTING" && "$EXISTING" != "null" ]]; then
  echo "⚠️  A PR for this branch already exists:"
  echo "    $EXISTING"
  echo "$EXISTING"
  exit 3
fi

# Create
echo "📬 Creating PR: $BRANCH → $BASE"
URL=$(gh pr create \
  --title "$TITLE" \
  --body-file pr-body.md \
  --base "$BASE" \
  --head "$BRANCH" \
  $DRAFT_FLAG)

echo "✅ PR created:"
echo "$URL"
