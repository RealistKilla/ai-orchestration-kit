#!/usr/bin/env python3
"""
Diagnose YouTube Shorts / Instagram Reels audience retention CSV exports.

Detects:
- 0-3s Hook Leak (>25 percentage point drop from start)
- Mid-video cliff drops (>8 percentage points between consecutive data points)
- Average retention & end/finish retention

Prints a markdown diagnosis block ready to paste into series/<name>/analytics/learnings.md.

Usage:
    python scripts/analyze_retention.py path/to/retention.csv
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

TIME_KEYS = ("second", "seconds", "timestamp", "time", "video position", "position", "elapsed")
RET_KEYS = ("retention", "percentage", "percent", "pct", "audience retention", "relative retention", "value")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze a Shorts/Reels audience retention CSV and report drop-offs."
    )
    parser.add_argument("csv_file", type=Path, help="Path to exported retention CSV file.")
    parser.add_argument(
        "--cliff-threshold",
        type=float,
        default=8.0,
        help="Single-step drop (in percentage points) flagged as a cliff (default: 8.0).",
    )
    parser.add_argument(
        "--hook-threshold",
        type=float,
        default=25.0,
        help="0-3s drop (in percentage points) flagged as a hook leak (default: 25.0).",
    )
    return parser.parse_args()


def pick_column(headers: list[str], candidates: tuple[str, ...]) -> str | None:
    lowered = [(h, h.strip().lower()) for h in headers]
    for cand in candidates:
        for orig, low in lowered:
            if low == cand or cand in low:
                return orig
    return None


def parse_time(raw: str) -> float | None:
    s = raw.strip()
    if not s:
        return None
    if ":" in s:
        parts = s.split(":")
        try:
            nums = [float(p) for p in parts]
        except ValueError:
            return None
        if len(nums) == 2:
            return nums[0] * 60 + nums[1]
        if len(nums) == 3:
            return nums[0] * 3600 + nums[1] * 60 + nums[2]
    m = re.search(r"[-+]?\d*\.?\d+", s)
    return float(m.group(0)) if m else None


def parse_pct(raw: str) -> float | None:
    s = raw.strip().replace("%", "").replace(",", "")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def fmt_sec(sec: float) -> str:
    total = max(0, int(round(sec)))
    mins, rem = divmod(total, 60)
    return f"{mins}:{rem:02d}"


def main() -> int:
    args = parse_args()
    if not args.csv_file.exists():
        print(f"ERROR: file not found: {args.csv_file}", file=sys.stderr)
        return 1

    with args.csv_file.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            print("ERROR: CSV file has no header row.", file=sys.stderr)
            return 1

        time_col = pick_column(reader.fieldnames, TIME_KEYS)
        ret_col = pick_column(reader.fieldnames, RET_KEYS)
        if not time_col or not ret_col:
            print(
                f"ERROR: could not detect time/retention columns from headers: {reader.fieldnames}",
                file=sys.stderr,
            )
            return 1

        points: list[tuple[float, float]] = []
        for row in reader:
            t = parse_time(row.get(time_col, ""))
            r = parse_pct(row.get(ret_col, ""))
            if t is not None and r is not None:
                points.append((t, r))

    if len(points) < 2:
        print("ERROR: need at least 2 valid numeric data points.", file=sys.stderr)
        return 1

    points.sort(key=lambda pair: pair[0])
    start_t, start_r = points[0]
    end_t, end_r = points[-1]
    avg_r = sum(r for _, r in points) / len(points)

    # Check 0-3s hook retention (closest point at or after 3s, else <= 5s)
    hook_point = None
    for pt in points[1:]:
        if pt[0] >= start_t + 3.0:
            hook_point = pt
            break
    if hook_point is None:
        hook_point = points[1]
    hook_drop = start_r - hook_point[1]

    cliffs: list[tuple[float, float, float, float]] = []
    for (t0, r0), (t1, r1) in zip(points, points[1:]):
        drop = r0 - r1
        if drop >= args.cliff_threshold:
            cliffs.append((t0, t1, drop, r1))

    print(f"## Retention Diagnosis — {args.csv_file.name}")
    print(f"- **Points analyzed:** {len(points)} ({fmt_sec(start_t)} to {fmt_sec(end_t)})")
    print(f"- **Average retention:** {avg_r:.1f}%")
    print(f"- **Finish retention ({fmt_sec(end_t)}):** {end_r:.1f}%")
    print(
        f"- **0–3s hook delta ({fmt_sec(start_t)} → {fmt_sec(hook_point[0])}):** "
        f"{start_r:.1f}% → {hook_point[1]:.1f}% (-{hook_drop:.1f} pp)"
    )

    if hook_drop >= args.hook_threshold:
        print(
            f"- **HOOK LEAK DETECTED** (-{hook_drop:.1f} pp >= {args.hook_threshold:.1f} pp): "
            "Open straight on action at 0.0s, add instant SFX + bold safe-zone hook text."
        )
    else:
        print("- **Hook Check:** Within target threshold.")

    if cliffs:
        print("- **Cliff Drops Detected:**")
        for t0, t1, drop, r1 in cliffs:
            print(
                f"  - `{fmt_sec(t0)} → {fmt_sec(t1)}`: **-{drop:.1f} pp** (down to {r1:.1f}%) "
                "— inspect matching beat in `script.md` for slow pacing or over-explanation."
            )
    else:
        print(f"- **Cliff Drops:** None >= {args.cliff_threshold:.1f} pp.")

    if end_r < 50.0:
        print(
            "- **Rule for Next Script:** Cut 20–30% off sluggish middle beats and snap the final "
            "punchline straight back into Frame 1 for a seamless loop."
        )
    else:
        print("- **Rule for Next Script:** Keep current pacing; test a sharper Frame 1 visual or title variant.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
