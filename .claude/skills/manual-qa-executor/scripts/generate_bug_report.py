#!/usr/bin/env python3
"""Render a single bug record as Markdown using the project's bug template.

Reads a JSON object describing one bug from stdin or a file and prints the
Markdown block to stdout.

Input JSON shape:
    {
      "id": "BUG-001",
      "title": "Login button does not submit form",
      "tc_id": "TC-001",
      "tc_title": "Login successfully",
      "step": "A4",
      "phase": "Phase A — Login",                  // optional
      "priority": "P0",                            // optional
      "severity": "Critical",                      // required
      "reporter": "Vien Bui",
      "reported_at": "2026-05-18 14:35",
      "environment": "Chrome 132 · macOS 15 · stage",  // optional
      "repro_steps": ["...", "...", "..."],
      "expected": "Dashboard displayed",
      "actual": "Page reloads but stays on /login",
      "screenshot": "screenshots/a4-failure.png",  // optional, "none" ok
      "log": "logs/console.txt",                   // optional, "none" ok
      "notes": "Reproduces only when Caps Lock is on"  // optional
    }

Usage:
    python3 generate_bug_report.py < bug.json
    python3 generate_bug_report.py bug.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def _row(label: str, value: str) -> str:
    return f"| **{label}** | {value} |"


def render(bug: dict) -> str:
    bid = bug.get("id", "BUG-???")
    title = bug.get("title", "<missing title>")
    step = bug["step"]
    phase = bug.get("phase")
    failed_step = f"{step}" + (f" ({phase})" if phase else "")

    lines = []
    lines.append(f"### {bid} — {title}")
    lines.append("")
    lines.append("| Field            | Value                                        |")
    lines.append("|------------------|----------------------------------------------|")
    lines.append(_row("Test Case", f"{bug.get('tc_id', '')} — {bug.get('tc_title', '')}".strip(" —")))
    lines.append(_row("Failed Step", failed_step))
    if bug.get("priority"):
        lines.append(_row("Priority", bug["priority"]))
    lines.append(_row("Severity", bug["severity"]))
    lines.append(_row("Reported by", bug.get("reporter", "unknown")))
    lines.append(_row("Reported on", bug.get("reported_at", "")))
    if bug.get("environment"):
        lines.append(_row("Environment", bug["environment"]))
    lines.append("")

    repro = bug.get("repro_steps") or []
    if isinstance(repro, str):
        repro = [s.strip() for s in repro.splitlines() if s.strip()]
    if repro:
        lines.append("#### Steps to Reproduce")
        for i, step_text in enumerate(repro, 1):
            lines.append(f"{i}. {step_text}")
        lines.append("")

    if bug.get("expected"):
        lines.append("#### Expected Result")
        lines.append(bug["expected"])
        lines.append("")

    lines.append("#### Actual Result")
    lines.append(bug.get("actual", "<not provided>"))
    lines.append("")

    screenshot = bug.get("screenshot") or "none"
    log = bug.get("log") or "none"
    lines.append("#### Evidence")
    lines.append(f"- Screenshot: {screenshot}")
    lines.append(f"- Log: {log}")
    lines.append("")

    if bug.get("notes"):
        lines.append("#### Notes")
        lines.append(bug["notes"])
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print("Usage: generate_bug_report.py [<bug.json>]", file=sys.stderr)
        return 2
    if len(argv) == 2:
        data = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    else:
        data = json.load(sys.stdin)
    sys.stdout.write(render(data))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
