#!/usr/bin/env bash
# run_quality_checks.sh
# Usage: bash run_quality_checks.sh
#
# Runs the standard backend quality gates in order: lint → test → build.
# Each gate is optional — if the npm script is missing, the gate is skipped
# with a warning. At least one gate must exist or the script fails.
#
# Exit codes:
#   0  — all present gates passed
#   1  — a gate failed (output already shown)
#   2  — no gates exist in package.json (misconfiguration)
#
# Monorepo support: if package.json has "workspaces", uses
# `npm run --workspaces --if-present <script>` so every workspace runs.

set -uo pipefail

if [[ ! -f package.json ]]; then
  echo "❌ No package.json in current directory."
  exit 2
fi

# Detect monorepo
IS_MONOREPO=0
if node -e "process.exit(require('./package.json').workspaces ? 0 : 1)" 2>/dev/null; then
  IS_MONOREPO=1
fi

has_script() {
  node -e "const p=require('./package.json'); process.exit((p.scripts && p.scripts['$1']) ? 0 : 1)" 2>/dev/null
}

run_script() {
  local name="$1"
  if [[ "$IS_MONOREPO" -eq 1 ]]; then
    npm run --workspaces --if-present "$name"
  else
    npm run "$name"
  fi
}

GATES_PRESENT=0
FAILED_GATE=""

for gate in lint test build; do
  if has_script "$gate"; then
    GATES_PRESENT=$((GATES_PRESENT + 1))
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "▶️  npm run $gate"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    if ! run_script "$gate"; then
      FAILED_GATE="$gate"
      break
    fi
    echo "✅ $gate — passed"
  else
    echo "⏭️  $gate — script not in package.json, skipped"
  fi
done

if [[ "$GATES_PRESENT" -eq 0 ]]; then
  echo ""
  echo "❌ No lint/test/build scripts found in package.json. Add at least one."
  exit 2
fi

if [[ -n "$FAILED_GATE" ]]; then
  echo ""
  echo "❌ Gate failed: $FAILED_GATE"
  exit 1
fi

echo ""
echo "✅ All present gates passed (${GATES_PRESENT}/3)."
exit 0
