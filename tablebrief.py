#!/usr/bin/env python3
"""TableBrief: an offline CSV profiler using only the Python standard library.

Paste or point it at a CSV file and get a faithful first look at the data:
shape, per-column types, missing values, numeric summaries, most common
values, and duplicate rows. No network calls, no third-party dependencies.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import statistics
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import date

MISSING = {"", "na", "n/a", "null", "none", "nan"}
_INT_RE = re.compile(r"^[+-]?\d+$")
_NUM_RE = re.compile(r"^[+-]?(\d+\.\d*|\.\d+|\d+)([eE][+-]?\d+)?$")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_BOOL = {"true", "false", "yes", "no"}


@dataclass
class ColumnProfile:
    name: str
    kind: str  # integer | number | date | boolean | text | empty
    missing: int
    missing_pct: float
    unique: int
    top_values: list = field(default_factory=list)  # [[value, count], ...]
    numeric: dict | None = None  # min/max/mean/median when numeric


@dataclass
class TableProfile:
    rows: int
    columns: int
    duplicate_rows: int
    profiles: list


def _is_missing(value: str) -> bool:
    return value.strip().lower() in MISSING


def _is_date(value: str) -> bool:
    if not _DATE_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def _infer_kind(values: list[str]) -> str:
    if not values:
        return "empty"
    if all(_INT_RE.match(v) for v in values):
        return "integer"
    if all(_NUM_RE.match(v) for v in values):
        return "number"
    if all(_is_date(v) for v in values):
        return "date"
    if all(v.lower() in _BOOL for v in values):
        return "boolean"
    return "text"


def profile_csv(text: str) -> TableProfile:
    """Profile CSV text (first row is the header)."""
    # Excel exports often start with a UTF-8 BOM; drop it so the first
    # column name stays clean (the demo's JS trim already does this).
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff")))
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        return TableProfile(rows=0, columns=0, duplicate_rows=0, profiles=[])

    header = [h.strip() or f"column_{i + 1}" for i, h in enumerate(rows[0])]
    data = rows[1:]
    width = len(header)
    # Normalize ragged rows: pad short rows, truncate long ones.
    data = [(row + [""] * width)[:width] for row in data]

    duplicates = len(data) - len({tuple(row) for row in data})

    profiles = []
    for idx, name in enumerate(header):
        cells = [row[idx].strip() for row in data]
        present = [c for c in cells if not _is_missing(c)]
        missing = len(cells) - len(present)
        kind = _infer_kind(present)
        numeric = None
        if kind in ("integer", "number") and present:
            nums = [float(v) for v in present]
            numeric = {
                "min": min(nums),
                "max": max(nums),
                "mean": round(statistics.fmean(nums), 4),
                "median": statistics.median(nums),
            }
        top = [[v, n] for v, n in Counter(present).most_common(3)]
        profiles.append(
            ColumnProfile(
                name=name,
                kind=kind,
                missing=missing,
                missing_pct=round(100 * missing / len(cells), 1) if cells else 0.0,
                unique=len(set(present)),
                top_values=top,
                numeric=numeric,
            )
        )
    return TableProfile(
        rows=len(data), columns=width, duplicate_rows=duplicates, profiles=profiles
    )


def render(profile: TableProfile) -> str:
    lines = [
        f"Table: {profile.rows} rows x {profile.columns} columns, "
        f"{profile.duplicate_rows} duplicate row(s)."
    ]
    for p in profile.profiles:
        line = (
            f"- {p.name} ({p.kind}): {p.unique} unique, "
            f"{p.missing} missing ({p.missing_pct}%)"
        )
        if p.numeric:
            n = p.numeric
            line += (
                f"; min {n['min']:g}, max {n['max']:g}, "
                f"mean {n['mean']:g}, median {n['median']:g}"
            )
        elif p.top_values:
            tops = ", ".join(f"{v} x{n}" for v, n in p.top_values)
            line += f"; top: {tops}"
        lines.append(line)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Profile a CSV file, offline.")
    parser.add_argument("file", nargs="?", help="CSV file (default: read stdin)")
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args(argv)

    if args.file:
        with open(args.file, newline="", encoding="utf-8-sig") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    profile = profile_csv(text)
    if args.json:
        print(json.dumps(asdict(profile), indent=2))
    else:
        print(render(profile))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
