#!/usr/bin/env python3
"""
Scaffold the next numbered episode inside a series from its episodes/_template/.

Usage:
    python scripts/new_episode.py 01-retro-32bit-action foundry-breach
    python scripts/new_episode.py retro-32bit-action hallway-loop --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERIES_DIR = ROOT / "series"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", value.strip().lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug


def find_series(query: str) -> Path | None:
    if not SERIES_DIR.exists():
        return None
    q = query.strip().lower()
    candidates = [
        p for p in SERIES_DIR.iterdir() if p.is_dir() and not p.name.startswith("_")
    ]
    for p in candidates:
        if p.name.lower() == q:
            return p
    for p in candidates:
        stripped = re.sub(r"^\d+-", "", p.name.lower())
        if stripped == q:
            return p
    matches = [p for p in candidates if q in p.name.lower()]
    if len(matches) == 1:
        return matches[0]
    return None


def next_episode_number(episodes_dir: Path) -> int:
    highest = 0
    if episodes_dir.exists():
        for child in episodes_dir.iterdir():
            if child.is_dir():
                m = re.match(r"^ep(\d+)", child.name, re.IGNORECASE)
                if m:
                    highest = max(highest, int(m.group(1)))
    return highest + 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create the next numbered episode directory inside a series."
    )
    parser.add_argument("series", help="Series folder name or slug (e.g., 01-retro-32bit-action)")
    parser.add_argument("episode_slug", help="Episode slug (e.g., foundry-breach)")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the episode path without creating files.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    series_path = find_series(args.series)
    if not series_path:
        print(f"ERROR: could not find unique series matching '{args.series}'.", file=sys.stderr)
        return 1

    ep_slug = slugify(args.episode_slug)
    if not ep_slug:
        print("ERROR: episode_slug must contain alphanumeric characters.", file=sys.stderr)
        return 1

    episodes_dir = series_path / "episodes"
    template_dir = episodes_dir / "_template"
    if not template_dir.exists():
        print(f"ERROR: episode template not found: {template_dir}", file=sys.stderr)
        return 1

    num = next_episode_number(episodes_dir)
    ep_folder = f"ep{num:03d}-{ep_slug}"
    dest = episodes_dir / ep_folder
    today = date.today().isoformat()

    if args.dry_run:
        print(f"[DRY RUN] Would create episode: {dest}")
        print(f"[DRY RUN] Would stamp id '{ep_folder}' and date '{today}' into markdown files.")
        if (template_dir / "episode_state.json").exists():
            print(
                f"[DRY RUN] Would stamp episode_id '{ep_folder}' and series "
                f"'{series_path.name}' into episode_state.json."
            )
        return 0

    shutil.copytree(template_dir, dest)

    for md in dest.glob("*.md"):
        text = md.read_text(encoding="utf-8")
        text = text.replace("epXXX-slug", ep_folder)
        if md.name == "brief.md" and "Created:" not in text:
            text = text.replace(
                "- **Stage:** idea",
                f"- **Created:** {today}\n- **Stage:** idea",
                1,
            )
        md.write_text(text, encoding="utf-8")

    state_file = dest / "episode_state.json"
    if state_file.exists():
        state = json.loads(state_file.read_text(encoding="utf-8"))
        state["episode_id"] = ep_folder
        state["series"] = series_path.name
        expected_bible = f"series/{series_path.name}/SERIES_BIBLE.md"
        current_bible = state.get("series_bible", "")
        if not current_bible or "{{" in current_bible or not current_bible.startswith(f"series/{series_path.name}/"):
            state["series_bible"] = expected_bible
        state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    print(f"Created episode: {dest}")
    print(f"Next: draft {dest / 'script.md'} and run:")
    print(f"  python scripts/lint_short.py {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
