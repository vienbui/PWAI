#!/usr/bin/env bash
# create_branch.sh
# Usage: bash create_branch.sh <type> "<short description>"
#
# Creates and checks out a new branch following the naming convention:
#   <type>/<kebab-case-short-description>
#
# - <type> must be one of: fix | feat | chore | perf | test
# - Description is slugified: lowercased, non-alphanumerics → dashes, trimmed.
# - On collision (local or remote), appends -2, -3, ... until unique.
# - Refuses to run from a detached HEAD.

set -euo pipefail

TYPE="${1:?Usage: $0 <fix|feat|chore|perf|test> \"short description\"}"
RAW_DESC="${2:?Usage: $0 <fix|feat|chore|perf|test> \"short description\"}"

case "$TYPE" in
  fix|feat|chore|perf|test) ;;
  *)
    echo "❌ Invalid type: $TYPE (must be fix | feat | chore | perf | test)"
    exit 2
    ;;
esac

# Refuse detached HEAD — workflow needs a tracked base
if ! git symbolic-ref -q HEAD >/dev/null; then
  echo "❌ Detached HEAD. Check out a base branch (e.g. 'git checkout main') first."
  exit 2
fi

# Slugify: lowercase, replace non-[a-z0-9] with dashes, collapse, trim
SLUG=$(echo "$RAW_DESC" \
  | tr '[:upper:]' '[:lower:]' \
  | sed -E 's/[^a-z0-9]+/-/g' \
  | sed -E 's/^-+|-+$//g')

if [[ -z "$SLUG" ]]; then
  echo "❌ Description produced an empty slug. Use ASCII letters/numbers."
  exit 2
fi

# Truncate to 40 chars on a word boundary
if [[ ${#SLUG} -gt 40 ]]; then
  SLUG="${SLUG:0:40}"
  SLUG="${SLUG%-*}"
fi

BASE_BRANCH="${TYPE}/${SLUG}"
BRANCH="$BASE_BRANCH"

# Refresh remote refs (best-effort; non-fatal if offline)
git fetch --quiet origin 2>/dev/null || true

# Collision: append -2, -3, ... until unique
i=2
while git show-ref --verify --quiet "refs/heads/${BRANCH}" \
   || git show-ref --verify --quiet "refs/remotes/origin/${BRANCH}"; do
  BRANCH="${BASE_BRANCH}-${i}"
  i=$((i + 1))
  if [[ $i -gt 50 ]]; then
    echo "❌ Could not find a unique branch name after 50 tries. Pick a different description."
    exit 2
  fi
done

git checkout -b "$BRANCH"
echo "✅ Created and checked out branch: $BRANCH"
