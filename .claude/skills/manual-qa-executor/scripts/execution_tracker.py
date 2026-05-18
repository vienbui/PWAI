#!/usr/bin/env python3
"""Persist and load manual-qa-executor session state to disk.

State is stored as JSON at
    .claude/skills/manual-qa-executor/assets/sessions/<session_id>.json

Subcommands:
    init        Create a new session JSON from a parsed test-case file.
    load        Print an existing session's JSON.
    record      Record a verdict for one step (and optional note).
    bug         Append a bug record to the current step's test case.
    finalize    Stamp `finished_at` and print the path.

This script is intentionally dependency-free. The skill (Claude) can also
manipulate the session JSON directly with Read/Edit — this script is a
convenience for shell-driven runs.

Usage examples:
    python3 execution_tracker.py init \\
        --parsed parsed.json --tester "Vien" --out session.json
    python3 execution_tracker.py record \\
        --session session.json --tc TC-001 --step A1 --verdict pass
    python3 execution_tracker.py record \\
        --session session.json --tc TC-001 --step A2 --verdict fail \\
        --note "Field rejected valid email"
    python3 execution_tracker.py bug \\
        --session session.json --tc TC-001 --step A2 \\
        --severity High --actual "Toast says 'invalid'" \\
        --repro "..." --evidence "screenshots/a2.png"
    python3 execution_tracker.py finalize --session session.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

VALID_VERDICTS = {"pass", "fail", "blocked", "skip", "not_executed"}


def _now() -> str:
    return dt.datetime.now().replace(microsecond=0).isoformat()


def _session_id(now: dt.datetime | None = None) -> str:
    now = now or dt.datetime.now()
    return "qa-" + now.strftime("%Y-%m-%d-%H%M")


def _read(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _write(path: str, data: dict) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def cmd_init(args: argparse.Namespace) -> int:
    parsed = _read(args.parsed)
    cases = []
    for tc in parsed.get("test_cases", []):
        cases.append({
            "id": tc["id"],
            "title": tc.get("title", ""),
            "priority": tc.get("priority", ""),
            "preconditions": tc.get("preconditions", []),
            "verdict": "pending",
            "steps": [
                {
                    "id": s["id"],
                    "phase": s.get("phase"),
                    "action": s["action"],
                    "expected": s["expected"],
                    "verdict": "pending",
                    "note": None,
                }
                for s in tc.get("steps", [])
            ],
            "bugs": [],
            "notes": [],
        })
    session = {
        "session_id": args.session_id or _session_id(),
        "tester": args.tester or "unknown",
        "source_file": parsed.get("source_file", ""),
        "started_at": _now(),
        "finished_at": None,
        "test_cases": cases,
    }
    _write(args.out, session)
    print(args.out)
    return 0


def cmd_load(args: argparse.Namespace) -> int:
    data = _read(args.session)
    json.dump(data, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


def _find_step(session: dict, tc_id: str, step_id: str) -> tuple[dict, dict]:
    for tc in session["test_cases"]:
        if tc["id"] == tc_id:
            for step in tc["steps"]:
                if step["id"] == step_id:
                    return tc, step
    raise SystemExit(f"step not found: {tc_id} / {step_id}")


def cmd_record(args: argparse.Namespace) -> int:
    if args.verdict not in VALID_VERDICTS:
        print(f"invalid verdict: {args.verdict}", file=sys.stderr)
        return 2
    session = _read(args.session)
    tc, step = _find_step(session, args.tc, args.step)
    step["verdict"] = args.verdict
    if args.note:
        step["note"] = args.note
    _recompute_case_verdict(tc)
    _write(args.session, session)
    print(f"{args.tc} / {args.step}: {args.verdict}")
    return 0


def cmd_bug(args: argparse.Namespace) -> int:
    session = _read(args.session)
    tc, step = _find_step(session, args.tc, args.step)
    next_bug_n = 1 + sum(len(c["bugs"]) for c in session["test_cases"])
    bug_id = f"BUG-{next_bug_n:03d}"
    tc["bugs"].append({
        "id": bug_id,
        "step": args.step,
        "phase": step.get("phase"),
        "severity": args.severity,
        "actual": args.actual,
        "repro": args.repro,
        "evidence": args.evidence,
        "reported_at": _now(),
    })
    _write(args.session, session)
    print(bug_id)
    return 0


def _recompute_case_verdict(tc: dict) -> None:
    verdicts = [s["verdict"] for s in tc["steps"]]
    if "fail" in verdicts:
        tc["verdict"] = "Failed"
    elif all(v == "pass" for v in verdicts):
        tc["verdict"] = "Passed"
    elif all(v in ("blocked", "not_executed", "pending") for v in verdicts):
        tc["verdict"] = "Blocked"
    elif any(v == "skip" for v in verdicts):
        tc["verdict"] = "Partial"
    else:
        tc["verdict"] = "In Progress"


def cmd_finalize(args: argparse.Namespace) -> int:
    session = _read(args.session)
    session["finished_at"] = _now()
    for tc in session["test_cases"]:
        _recompute_case_verdict(tc)
    _write(args.session, session)
    print(args.session)
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("--parsed", required=True)
    p_init.add_argument("--tester")
    p_init.add_argument("--session-id", dest="session_id")
    p_init.add_argument("--out", required=True)
    p_init.set_defaults(func=cmd_init)

    p_load = sub.add_parser("load")
    p_load.add_argument("--session", required=True)
    p_load.set_defaults(func=cmd_load)

    p_record = sub.add_parser("record")
    p_record.add_argument("--session", required=True)
    p_record.add_argument("--tc", required=True)
    p_record.add_argument("--step", required=True)
    p_record.add_argument("--verdict", required=True)
    p_record.add_argument("--note")
    p_record.set_defaults(func=cmd_record)

    p_bug = sub.add_parser("bug")
    p_bug.add_argument("--session", required=True)
    p_bug.add_argument("--tc", required=True)
    p_bug.add_argument("--step", required=True)
    p_bug.add_argument("--severity", required=True,
                       choices=["Critical", "High", "Medium", "Low"])
    p_bug.add_argument("--actual", required=True)
    p_bug.add_argument("--repro", required=True)
    p_bug.add_argument("--evidence", default="none")
    p_bug.set_defaults(func=cmd_bug)

    p_fin = sub.add_parser("finalize")
    p_fin.add_argument("--session", required=True)
    p_fin.set_defaults(func=cmd_finalize)

    args = parser.parse_args(argv[1:])
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
