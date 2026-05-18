#!/usr/bin/env python3
"""Render the final execution summary Markdown from a session JSON.

Usage:
    python3 generate_summary.py <session.json> [--out docs/qa-execution-...md]

If --out is omitted, prints to stdout.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

VERDICT_EMOJI = {
    "Passed": "✅",
    "Failed": "❌",
    "Blocked": "⛔",
    "Partial": "⚠️",
    "In Progress": "🔄",
    "pending": "⏳",
}


def _count_step_verdicts(session: dict) -> Counter:
    c: Counter = Counter()
    for tc in session["test_cases"]:
        for step in tc["steps"]:
            c[step["verdict"]] += 1
    return c


def _count_case_verdicts(session: dict) -> Counter:
    return Counter(tc["verdict"] for tc in session["test_cases"])


def render(session: dict) -> str:
    case_counts = _count_case_verdicts(session)
    step_counts = _count_step_verdicts(session)
    total_cases = len(session["test_cases"])
    total_bugs = sum(len(tc["bugs"]) for tc in session["test_cases"])

    out: list[str] = []
    out.append("# Manual QA Execution Summary")
    out.append("")
    out.append(f"**Session ID:** `{session['session_id']}`  ")
    out.append(f"**Tester:** {session.get('tester', 'unknown')}  ")
    out.append(f"**Source file:** `{session.get('source_file', '')}`  ")
    out.append(f"**Started:** {session.get('started_at', '')}  ")
    out.append(f"**Finished:** {session.get('finished_at') or '(in progress)'}  ")
    out.append("")

    out.append("## Totals")
    out.append("")
    out.append("| Scope | Verdict | Count |")
    out.append("|-------|---------|-------|")
    out.append(f"| Test cases | Total | {total_cases} |")
    for verdict in ("Passed", "Failed", "Blocked", "Partial", "In Progress", "pending"):
        if case_counts.get(verdict):
            out.append(
                f"| Test cases | {VERDICT_EMOJI.get(verdict, '')} {verdict} | {case_counts[verdict]} |"
            )
    for verdict in ("pass", "fail", "blocked", "skip", "not_executed", "pending"):
        if step_counts.get(verdict):
            out.append(f"| Steps | {verdict} | {step_counts[verdict]} |")
    out.append(f"| Bugs filed | — | {total_bugs} |")
    out.append("")

    out.append("## Test Cases")
    out.append("")
    out.append("| TC-ID | Title | Priority | Verdict | Failed steps | Bugs |")
    out.append("|-------|-------|----------|---------|--------------|------|")
    for tc in session["test_cases"]:
        failed = sum(1 for s in tc["steps"] if s["verdict"] == "fail")
        verdict = tc["verdict"]
        emoji = VERDICT_EMOJI.get(verdict, "")
        out.append(
            f"| {tc['id']} | {tc.get('title', '')} | {tc.get('priority', '')} | "
            f"{emoji} {verdict} | {failed} | {len(tc['bugs'])} |"
        )
    out.append("")

    # Per-case step recap
    out.append("## Step Detail")
    out.append("")
    for tc in session["test_cases"]:
        out.append(f"### {tc['id']} — {tc.get('title', '')}")
        out.append("")
        out.append("| Step | Phase | Verdict | Note |")
        out.append("|------|-------|---------|------|")
        for s in tc["steps"]:
            note = (s.get("note") or "").replace("|", "\\|")
            phase = s.get("phase") or ""
            out.append(f"| {s['id']} | {phase} | {s['verdict']} | {note} |")
        out.append("")

    # Bug reports
    if total_bugs:
        out.append("## Bug Reports")
        out.append("")
        for tc in session["test_cases"]:
            for bug in tc["bugs"]:
                out.append(f"### {bug['id']} — {bug.get('title') or 'Failure at ' + bug['step']}")
                out.append("")
                out.append("| Field | Value |")
                out.append("|-------|-------|")
                out.append(f"| **Test Case** | {tc['id']} — {tc.get('title', '')} |")
                out.append(f"| **Failed Step** | {bug['step']}"
                           + (f" ({bug.get('phase')})" if bug.get('phase') else "") + " |")
                out.append(f"| **Severity** | {bug['severity']} |")
                out.append(f"| **Reported by** | {session.get('tester', 'unknown')} |")
                out.append(f"| **Reported on** | {bug.get('reported_at', '')} |")
                out.append("")
                out.append("**Actual:** " + bug.get("actual", ""))
                out.append("")
                out.append("**Reproduction:**")
                out.append("")
                out.append(bug.get("repro", ""))
                out.append("")
                out.append(f"**Evidence:** {bug.get('evidence', 'none')}")
                out.append("")

    # Notes
    notes = []
    for tc in session["test_cases"]:
        for n in tc.get("notes", []):
            notes.append(f"- [{tc['id']}] {n}")
        for s in tc["steps"]:
            if s.get("note") and s["verdict"] not in ("fail",):
                notes.append(f"- [{tc['id']} / {s['id']}] {s['note']}")
    if notes:
        out.append("## Notes")
        out.append("")
        out.extend(notes)
        out.append("")

    return "\n".join(out).rstrip() + "\n"


def _default_out_path(session: dict) -> str:
    started = session.get("started_at") or dt.datetime.now().isoformat()
    try:
        d = dt.datetime.fromisoformat(started)
    except ValueError:
        d = dt.datetime.now()
    return f"docs/qa-execution-{d.strftime('%Y-%m-%d-%H%M')}.md"


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("session", help="Path to the session JSON")
    p.add_argument("--out", help="Output Markdown path; if omitted, stdout")
    args = p.parse_args(argv[1:])

    session = json.loads(Path(args.session).read_text(encoding="utf-8"))
    md = render(session)

    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(md, encoding="utf-8")
        print(args.out)
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
