#!/usr/bin/env bash
# commit_changes.sh
# Usage: bash commit_changes.sh "<full conventional commit message>"
#
# Stages all modified/added files tracked by git (NOT untracked-everywhere) and
# creates a commit. Refuses to commit obvious secrets. Never uses --amend or
# --no-verify.

set -euo pipefail

MSG="${1:?Usage: $0 \"<commit message>\"}"

# Sanity: must have something to commit
if [[ -z "$(git status --porcelain)" ]]; then
  echo "❌ No changes to commit."
  exit 2
fi

# Refuse to commit common secret files even if user staged them
SECRET_PATTERNS=(
  ".env"
  ".env.local"
  ".env.production"
  "credentials.json"
  "secrets.json"
  "id_rsa"
  "id_ed25519"
  ".npmrc"
)

STAGED_NEW=$(git status --porcelain | grep -E '^(A |M |\?\?)' | awk '{print $2}')
for f in $STAGED_NEW; do
  for pat in "${SECRET_PATTERNS[@]}"; do
    if [[ "$f" == *"$pat" ]]; then
      echo "❌ Refusing to commit: $f matches secret pattern '$pat'."
      echo "   If this is intentional, commit manually and confirm."
      exit 2
    fi
  done
done

# Stage tracked modifications and any new files the workflow explicitly created.
# We use `git add -u` for modifications/deletions of tracked files, then add
# untracked files individually so we have a clear record (no blanket `git add .`).
git add -u

UNTRACKED=$(git ls-files --others --exclude-standard)
if [[ -n "$UNTRACKED" ]]; then
  echo "📎 Adding untracked files:"
  while IFS= read -r f; do
    echo "   + $f"
    git add -- "$f"
  done <<< "$UNTRACKED"
fi

if [[ -z "$(git diff --cached --name-only)" ]]; then
  echo "❌ Nothing staged after add step. Abort."
  exit 2
fi

# Commit. Hooks run normally — if they fail, we surface the error and bail so
# the caller can fix the underlying issue and create a NEW commit.
git commit -m "$MSG"

echo ""
echo "✅ Commit created:"
git log -1 --oneline
