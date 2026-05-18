#!/usr/bin/env python3
"""
apply_patch.py
--------------
Applies a Claude-generated unified diff patch safely.

Usage:
  python apply_patch.py <patch_file> [--dry-run] [--repo-root <path>]

Options:
  --dry-run     Show what would change without writing anything.
  --repo-root   Root of the git repo (defaults to cwd).

Exit codes:
  0  All hunks applied successfully.
  1  One or more hunks failed to apply (details printed to stderr).
  2  Usage error.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply a unified diff patch safely.")
    parser.add_argument("patch_file", help="Path to the .patch file")
    parser.add_argument("--dry-run", action="store_true", help="Check only; do not write")
    parser.add_argument("--repo-root", default=".", help="Git repo root directory")
    args = parser.parse_args()

    patch_path = Path(args.patch_file).resolve()
    if not patch_path.exists():
        print(f"Error: patch file not found: {patch_path}", file=sys.stderr)
        return 2

    repo_root = Path(args.repo_root).resolve()

    # ── Verify we're in a git repo ────────────────────────────────────────────
    result = run(["git", "rev-parse", "--show-toplevel"], cwd=str(repo_root))
    if result.returncode != 0:
        print("Error: not inside a git repository.", file=sys.stderr)
        print("Use --repo-root to point to a valid repo.", file=sys.stderr)
        return 2

    git_root = result.stdout.strip()

    # ── Dry run: check the patch applies cleanly ──────────────────────────────
    check_cmd = ["git", "apply", "--check", "--whitespace=nowarn", str(patch_path)]
    check = run(check_cmd, cwd=git_root)

    if check.returncode != 0:
        print("❌ Patch does not apply cleanly:", file=sys.stderr)
        print(check.stderr, file=sys.stderr)
        print("\nTip: the working tree may have uncommitted changes that conflict.", file=sys.stderr)
        print("     Run `git stash` and retry, or use --dry-run to inspect.", file=sys.stderr)
        return 1

    if args.dry_run:
        # Show what would change
        stat_cmd = ["git", "apply", "--stat", "--whitespace=nowarn", str(patch_path)]
        stat = run(stat_cmd, cwd=git_root)
        print("✅ Dry run — patch applies cleanly. Changes that would be made:")
        print(stat.stdout or stat.stderr)
        return 0

    # ── Apply the patch ───────────────────────────────────────────────────────
    apply_cmd = ["git", "apply", "--whitespace=nowarn", str(patch_path)]
    apply = run(apply_cmd, cwd=git_root)

    if apply.returncode != 0:
        print("❌ Patch application failed:", file=sys.stderr)
        print(apply.stderr, file=sys.stderr)
        return 1

    # ── Report applied files ──────────────────────────────────────────────────
    stat_cmd = ["git", "apply", "--stat", "--whitespace=nowarn", str(patch_path)]
    # Re-read the stat from the patch header since it's already applied
    with open(patch_path) as f:
        lines = [l for l in f if l.startswith("---") or l.startswith("+++")]
    changed = sorted({l[4:].strip().lstrip("b/") for l in lines if l.startswith("+++ b/")})

    print(f"✅ Patch applied successfully.")
    if changed:
        print("   Files modified:")
        for f in changed:
            print(f"     • {f}")
    print(f"\nTo review: git diff HEAD")
    print(f"To undo:   git checkout -- .")
    return 0


if __name__ == "__main__":
    sys.exit(main())
