#!/usr/bin/env python3
"""Parse a Markdown test case file into structured JSON.

Supports two layouts (see references/testcase_format.md):
  Format A — Simple:  `# TC001 - Title` + `## Test Steps` table
  Format B — Phased:  `## TC-001 — Title` + `#### Phase X` step tables

Usage:
    python3 parse_md_testcase.py <path-to-md>

Output: JSON to stdout, shape:
    {
      "source_file": "...",
      "test_cases": [
        {
          "id": "TC-001",
          "title": "...",
          "priority": "P0" | "High" | ...,
          "preconditions": ["..."],
          "steps": [
            {"id": "A1", "action": "...", "expected": "...", "phase": "..."}
          ],
          "assertions": [{"n": "1", "assertion": "...", "type": "..."}]
        }
      ]
    }
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Iterable

TC_ID_RE = re.compile(r"\bTC[-_]?(\d+)\b", re.IGNORECASE)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
TABLE_ROW_RE = re.compile(r"^\|(.+)\|\s*$")
TABLE_SEP_RE = re.compile(r"^\|\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|\s*$")


def _split_row(line: str) -> list[str]:
    # Strip leading/trailing pipe, split on |, trim each cell.
    inner = line.strip().strip("|")
    return [c.strip() for c in inner.split("|")]


def _normalize_id(raw: str) -> str:
    m = TC_ID_RE.search(raw)
    if not m:
        return raw.strip()
    return f"TC-{int(m.group(1)):03d}"


def _normalize_priority(raw: str) -> str:
    s = raw.strip()
    # Cut off at separators that indicate the next metadata field, e.g.
    # "**Priority:** P1 · **Type:** ..." → keep only "P1".
    s = re.split(r"\s*(?:·|\||\*\*|\s{2,})\s*", s, maxsplit=1)[0]
    # Strip markdown emphasis and trailing parenthetical e.g. "P0 (Critical)"
    s = re.sub(r"\*+", "", s).strip()
    s = re.sub(r"\s*\(.*\)\s*$", "", s).strip()
    return s


def _strip_emoji(s: str) -> str:
    # Strip common decorative chars from headings without external deps.
    return re.sub(r"[☀-➿\U0001F300-\U0001FAFF]", "", s).strip()


def _iter_blocks(lines: list[str]) -> Iterable[tuple[int, str, int, str]]:
    """Yield (line_index, kind, depth, text) tuples where kind is
    'heading' (depth = 1..6) or 'line' (depth = 0)."""
    for i, raw in enumerate(lines):
        m = HEADING_RE.match(raw)
        if m:
            yield i, "heading", len(m.group(1)), m.group(2).strip()
        else:
            yield i, "line", 0, raw


def _collect_tables(lines: list[str], start: int, end: int) -> list[list[list[str]]]:
    """Find Markdown pipe tables between line indices [start, end) and
    return them as a list of tables (each a list of row-cells lists)."""
    tables: list[list[list[str]]] = []
    i = start
    while i < end:
        if TABLE_ROW_RE.match(lines[i]) and i + 1 < end and TABLE_SEP_RE.match(lines[i + 1]):
            header = _split_row(lines[i])
            rows: list[list[str]] = []
            j = i + 2
            while j < end and TABLE_ROW_RE.match(lines[j]):
                rows.append(_split_row(lines[j]))
                j += 1
            tables.append([header] + rows)
            i = j
        else:
            i += 1
    return tables


def _bullets(lines: list[str], start: int, end: int) -> list[str]:
    out = []
    for raw in lines[start:end]:
        s = raw.strip()
        if s.startswith(("- ", "* ", "+ ")):
            out.append(s[2:].strip())
    return out


def _find_section(headings: list[tuple[int, int, str]], name: str,
                  scope_end: int, after: int = 0) -> tuple[int, int] | None:
    """Find a section heading matching `name` (case-insensitive contains).
    Returns (content_start_line, content_end_line) or None."""
    name_lc = name.lower()
    for idx, (line_idx, depth, text) in enumerate(headings):
        if line_idx < after or line_idx >= scope_end:
            continue
        if name_lc in _strip_emoji(text).lower():
            # content goes from next line until the next heading at
            # the same or shallower depth (within scope_end).
            content_start = line_idx + 1
            content_end = scope_end
            for nxt_line, nxt_depth, _ in headings[idx + 1:]:
                if nxt_line >= scope_end:
                    break
                if nxt_depth <= depth:
                    content_end = nxt_line
                    break
            return content_start, content_end
    return None


def _parse_case(lines: list[str], headings: list[tuple[int, int, str]],
                case_start_idx: int, case_end_idx: int,
                heading_depth: int, raw_heading: str) -> dict:
    """Parse a single test case section from `case_start_idx` (line of the
    case heading) to `case_end_idx` (line of the next case or EOF)."""

    tc_id = _normalize_id(raw_heading)
    # Title = heading text after the ID + separator
    title = re.sub(r"^.*?TC[-_]?\d+\s*[-—:]?\s*", "", raw_heading, flags=re.I).strip()
    title = _strip_emoji(title)

    # Priority — try the inline `**Priority:**` pattern first.
    priority = ""
    for line in lines[case_start_idx:case_end_idx]:
        m = re.match(r"\s*\*+\s*Priority\s*:?\s*\*+\s*:?\s*(.+)", line, re.I)
        if m:
            priority = _normalize_priority(m.group(1))
            break
    if not priority:
        sec = _find_section(headings, "priority", case_end_idx, after=case_start_idx)
        if sec:
            for raw in lines[sec[0]:sec[1]]:
                s = raw.strip()
                if s:
                    priority = _normalize_priority(s)
                    break

    # Pre-conditions
    preconditions: list[str] = []
    for hdr in ("pre-condition", "precondition"):
        sec = _find_section(headings, hdr, case_end_idx, after=case_start_idx)
        if sec:
            preconditions = _bullets(lines, sec[0], sec[1])
            if preconditions:
                break

    # Steps — collect all tables under any "Phase" sub-heading, OR a
    # single "Test Steps" / "Step-by-Step" / "Steps" section.
    steps: list[dict] = []

    # Try Format B: any "Phase ..." headings within the case.
    phase_headings = [
        (line_idx, depth, text) for (line_idx, depth, text) in headings
        if case_start_idx < line_idx < case_end_idx
        and re.match(r"phase\b", _strip_emoji(text).strip(), re.I)
    ]
    if phase_headings:
        # For each phase, find its scope (until the next heading of same/shallower
        # depth within the case) and collect tables.
        for i, (ph_line, ph_depth, ph_text) in enumerate(phase_headings):
            ph_end = case_end_idx
            for nxt_line, nxt_depth, _ in headings:
                if nxt_line <= ph_line:
                    continue
                if nxt_line >= case_end_idx:
                    break
                if nxt_depth <= ph_depth:
                    ph_end = nxt_line
                    break
            for table in _collect_tables(lines, ph_line + 1, ph_end):
                if len(table) < 2:
                    continue
                header = [h.lower() for h in table[0]]
                # Expect at least 3 columns
                if len(header) < 3:
                    continue
                for row in table[1:]:
                    if len(row) < 3:
                        continue
                    steps.append({
                        "id": row[0],
                        "action": row[1],
                        "expected": row[2],
                        "phase": _strip_emoji(ph_text),
                    })

    if not steps:
        # Format A fallback: "Test Steps" / "Steps" / "Step-by-Step" section
        for hdr in ("step-by-step", "test steps", "steps"):
            sec = _find_section(headings, hdr, case_end_idx, after=case_start_idx)
            if sec:
                tables = _collect_tables(lines, sec[0], sec[1])
                step_no = 1
                for table in tables:
                    if len(table) < 2:
                        continue
                    for row in table[1:]:
                        if len(row) < 3:
                            continue
                        sid = row[0] if row[0] else str(step_no)
                        steps.append({
                            "id": sid,
                            "action": row[1],
                            "expected": row[2],
                            "phase": None,
                        })
                        step_no += 1
                if steps:
                    break

    if not steps:
        # Last-resort fallback: any step-shaped table inside the case scope.
        # A "step-shaped" table has 3+ columns and its header column 0 looks
        # like "Step" (case-insensitive).
        for table in _collect_tables(lines, case_start_idx + 1, case_end_idx):
            if len(table) < 2 or len(table[0]) < 3:
                continue
            header_lc = [c.lower() for c in table[0]]
            if not header_lc[0].startswith("step"):
                continue
            step_no = 1
            for row in table[1:]:
                if len(row) < 3:
                    continue
                sid = row[0] if row[0] else str(step_no)
                steps.append({
                    "id": sid,
                    "action": row[1],
                    "expected": row[2],
                    "phase": None,
                })
                step_no += 1
            if steps:
                break

    # Assertions (Format B only)
    assertions: list[dict] = []
    sec = _find_section(headings, "assertion", case_end_idx, after=case_start_idx)
    if sec:
        for table in _collect_tables(lines, sec[0], sec[1]):
            if len(table) < 2:
                continue
            for row in table[1:]:
                if len(row) >= 2:
                    assertions.append({
                        "n": row[0] if len(row) >= 1 else "",
                        "assertion": row[1] if len(row) >= 2 else "",
                        "type": row[2] if len(row) >= 3 else "",
                    })

    return {
        "id": tc_id,
        "title": title,
        "priority": priority,
        "preconditions": preconditions,
        "steps": steps,
        "assertions": assertions,
    }


def parse_file(path: str) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    headings = [
        (line_idx, depth, text)
        for (line_idx, kind, depth, text) in _iter_blocks(lines)
        if kind == "heading"
    ]

    # Test case boundaries: any heading whose text contains a TC-ID.
    case_anchors: list[tuple[int, int, str]] = []
    for line_idx, depth, htext in headings:
        if TC_ID_RE.search(htext):
            case_anchors.append((line_idx, depth, htext))

    if not case_anchors:
        return {"source_file": path, "test_cases": []}

    test_cases = []
    for i, (line_idx, depth, htext) in enumerate(case_anchors):
        # Case extends until the next case anchor of equal or shallower depth.
        end = len(lines)
        for nxt_line, nxt_depth, _ in case_anchors[i + 1:]:
            if nxt_depth <= depth:
                end = nxt_line
                break
        test_cases.append(_parse_case(lines, headings, line_idx, end, depth, htext))

    return {"source_file": path, "test_cases": test_cases}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: parse_md_testcase.py <path-to-md>", file=sys.stderr)
        return 2
    result = parse_file(argv[1])
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
