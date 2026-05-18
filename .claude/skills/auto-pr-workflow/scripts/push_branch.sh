#!/usr/bin/env bash
# push_branch.sh
# Usage: bash push_branch.sh
#
# Pushes the current branch with upstream tracking. Refuses to:
#   - push from a detached HEAD
#   - push directly to main / master / develop / trunk
#   - force-push
#
# On a non-fast-forward failure, exits with code 3 so the caller can ask the
# user how to proceed (re-pull, force-with-lease, etc.) — never silently rewrites.

set -euo pipefail

# Detached HEAD guard
if ! git symbolic-ref -q HEAD >/dev/null; then
  echo "❌ Detached HEAD — refusing to push."
  exit 2
fi

BRANCH=$(git rev-parse --abbrev-ref HEAD)

# Protected-branch guard
case "$BRANCH" in
  main|master|develop|trunk)
    echo "❌ Refusing to push directly to protected branch: $BRANCH"
    echo "   Create a feature branch first."
    exit 2
    ;;
esac

# Verify origin exists
if ! git remote get-url origin >/dev/null 2>&1; then
  echo "❌ No 'origin' remote configured."
  exit 2
fi

echo "📤 Pushing $BRANCH to origin..."
if git push -u origin "$BRANCH"; then
  echo "✅ Pushed: origin/$BRANCH"
  exit 0
else
  rc=$?
  echo ""
  echo "❌ Push failed (exit $rc)."
  echo "   If this is a non-fast-forward, investigate the divergence before"
  echo "   force-pushing. Never use --force without explicit user confirmation."
  exit 3
fi
