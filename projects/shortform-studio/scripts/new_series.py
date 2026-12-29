#!/usr/bin/env python3
"""
Scaffold a new short-form video series under series/ and register its skills
in .agents/skills.json (idempotently).

Usage:
    python scripts/new_series.py cyber-noir "Cyber Noir Detective" --description "Rainy synth-noir micro-thrillers"
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERIES_DIR = ROOT / "series"
TEMPLATE_DIR = SERIES_DIR / "_template"
SKILLS_JSON = ROOT / ".agents" / "skills.json"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", value.strip().lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug


def next_series_number() -> int:
    highest = 0
    if SERIES_DIR.exists():
        for child in SERIES_DIR.iterdir():
            if child.is_dir():
                m = re.match(r"^(\d+)-", child.name)
                if m:
                    highest = max(highest, int(m.group(1)))
    return highest + 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a new series folder from series/_template/ and register its skills."
    )
    parser.add_argument("slug", help="Lowercase hyphenated slug (e.g., cyber-noir)")
    parser.add_argument("title", help='Display title (e.g., "Cyber Noir")')
    parser.add_argument(
        "--description",
        default="Short-form vertical video series for YouTube Shorts and Instagram Reels.",
        help="One-line description of the series.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without creating files or editing .agents/skills.json.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    slug = slugify(args.slug)
    if not slug:
        print("ERROR: slug must contain alphanumeric characters.", file=sys.stderr)
        return 1

    if not TEMPLATE_DIR.exists():
        print(f"ERROR: template directory missing: {TEMPLATE_DIR}", file=sys.stderr)
        return 1

    # Check if slug already exists
    for child in SERIES_DIR.iterdir():
        if child.is_dir() and re.match(rf"^\d+-{re.escape(slug)}$", child.name):
            print(f"ERROR: series '{child.name}' already exists.", file=sys.stderr)
            return 1

    num = next_series_number()
    folder_name = f"{num:02d}-{slug}"
    dest = SERIES_DIR / folder_name
    rel_skills_path = f"series/{folder_name}/.agents/skills"

    replacements = {
        "{{SLUG}}": slug,
        "{{TITLE}}": args.title.strip(),
        "{{DESCRIPTION}}": args.description.strip(),
    }

    if args.dry_run:
        print(f"[DRY RUN] Would create: {dest}")
        print(f"[DRY RUN] Starter skill: {dest / '.agents' / 'skills' / f'{slug}-production' / 'SKILL.md'}")
        print(f"[DRY RUN] Would register in {SKILLS_JSON}: {{'path': '{rel_skills_path}'}}")
        return 0

    shutil.copytree(TEMPLATE_DIR, dest)

    # Rename any path containing {{SLUG}} (deepest first)
    for path in sorted(dest.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if "{{SLUG}}" in path.name:
            new_name = path.name.replace("{{SLUG}}", slug)
            path.rename(path.with_name(new_name))

    # Replace placeholders in text files
    text_exts = {".md", ".csv", ".json", ".txt", ".yaml", ".yml", ".py", ".ps1"}
    for path in dest.rglob("*"):
        if path.is_file() and path.suffix.lower() in text_exts:
            content = path.read_text(encoding="utf-8")
            updated = content
            for key, val in replacements.items():
                updated = updated.replace(key, val)
            if updated != content:
                path.write_text(updated, encoding="utf-8")

    # Update .agents/skills.json idempotently
    if SKILLS_JSON.exists():
        data = json.loads(SKILLS_JSON.read_text(encoding="utf-8"))
    else:
        SKILLS_JSON.parent.mkdir(parents=True, exist_ok=True)
        data = {}

    entries = data.setdefault("entries", [])
    if not any(entry.get("path") == rel_skills_path for entry in entries):
        entries.append({"path": rel_skills_path})
        SKILLS_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    print(f"Created series: {dest}")
    print(f"Registered skills path in .agents/skills.json: {rel_skills_path}")
    print(f"Next: edit {dest / 'SERIES_BIBLE.md'} and run:")
    print(f"  python scripts/new_episode.py {folder_name} pilot-episode")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
