#!/usr/bin/env python3
"""
Lint a YouTube Shorts / Instagram Reels episode folder or markdown file for:
- Script spoken duration estimate (~150 wpm, ideal 15-55s)
- Presence of a 0-3s hook beat
- Common "AI slop" clichés
- Publish metadata (YT Shorts title <= 60 chars, IG Reels 125-char fold hook, 3-5 hashtags)

Usage:
    python scripts/lint_short.py series/01-retro-32bit-action/episodes/ep001-foundry-breach
    python scripts/lint_short.py path/to/script.md --strict
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BANNED_CLICHES = [
    r"\bin a world where\b",
    r"\bbuckle up\b",
    r"\blet['’]?s dive in\b",
    r"\bgame[- ]changer\b",
    r"\bunleash\b",
    r"\bdelve\b",
    r"\bin today['’]?s video\b",
    r"\bdon['’]?t forget to like\b",
    r"\bhit the bell\b",
    r"\bwait until the end\b",
    r"\bhave you ever wondered\b",
    r"\bnext[- ]level\b",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Lint a Short/Reel episode folder or script.")
    parser.add_argument("target", type=Path, help="Episode directory or markdown file path.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero on warnings as well as errors.",
    )
    return parser.parse_args()


def extract_spoken_words(script_text: str) -> int:
    # 1. Verbose Scene-First Screenplay dialogue blocks: > **SPEAKER:** "Spoken line."
    screenplay_lines = re.findall(
        r'^\s*>\s*\*\*[^*]+\*\*\s*:?\s*["\u201c](.+?)["\u201d]',
        script_text,
        flags=re.MULTILINE,
    )
    if screenplay_lines:
        source = " ".join(screenplay_lines)
        words = re.findall(r"[A-Za-z0-9']+", source)
        return len(words)

    # 2. Legacy 4+-column markdown beat table
    spoken_chunks: list[str] = []
    for line in script_text.splitlines():
        if line.strip().startswith("|") and "---" not in line:
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) >= 4 and cols[0].lower() != "time":
                spoken_chunks.append(cols[3])
    source = " ".join(spoken_chunks) if spoken_chunks else script_text
    words = re.findall(r"[A-Za-z0-9']+", source)
    return len(words)


def check_script(path: Path, warnings: list[str], errors: list[str], notes: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    word_count = extract_spoken_words(text)
    est_sec = round(word_count / 2.5, 1)  # ~150 wpm = 2.5 words/sec
    notes.append(f"Script ({path.name}): ~{word_count} spoken/audio words (~{est_sec}s @ 150 wpm)")

    if est_sec > 65:
        warnings.append(
            f"Script spoken audio estimates ~{est_sec}s (over 65s Shorts/Reels target ceiling)."
        )

    if not re.search(r"(scene\s*1|hook|0\.0|0–3|0-3|0\.0–)", text, re.IGNORECASE):
        errors.append(f"{path.name}: No explicit 0-3s HOOK / Scene 1 beat detected.")

    lowered = text.lower()
    for pattern in BANNED_CLICHES:
        match = re.search(pattern, lowered)
        if match:
            warnings.append(f"{path.name}: AI cliché detected -> '{match.group(0)}'")


def check_publish(path: Path, warnings: list[str], notes: list[str]) -> None:
    text = path.read_text(encoding="utf-8")

    # YouTube Shorts title (only capture on the same line, never cross newline)
    m_title = re.search(r"\*\*Title[^*]*\*\*[ \t]*([^\r\n]*)", text)
    if m_title:
        title = m_title.group(1).strip().strip("`")
        if not title:
            notes.append("publish.md: YouTube Shorts title not filled in yet.")
        elif len(title) > 60:
            warnings.append(
                f"publish.md: YT Shorts title is {len(title)} chars (recommend <= 60 for mobile)."
            )
        else:
            notes.append(f"publish.md: YT Shorts title OK ({len(title)} chars).")

    # Hashtags per section
    yt_part = ""
    ig_part = ""
    sections = re.split(r"^##\s+", text, flags=re.MULTILINE)
    for sec in sections:
        if sec.lower().startswith("youtube shorts"):
            yt_part = sec
        elif sec.lower().startswith("instagram reels"):
            ig_part = sec

    if yt_part:
        yt_tags = re.findall(r"#\w+", yt_part)
        if yt_tags and not (3 <= len(yt_tags) <= 5):
            warnings.append(
                f"publish.md: YouTube Shorts has {len(yt_tags)} hashtags (recommend 3-5)."
            )

    if ig_part:
        ig_tags = re.findall(r"#\w+", ig_part)
        if ig_tags and not (3 <= len(ig_tags) <= 5):
            warnings.append(
                f"publish.md: Instagram Reels has {len(ig_tags)} hashtags (recommend 3-5)."
            )

        m_cap = re.search(
            r"\*\*Caption[^*]*\*\*[ \t]*\r?\n(.*?)(?:\r?\n-\s+\*\*|\Z)",
            ig_part,
            flags=re.DOTALL,
        )
        if m_cap:
            cap_lines = [
                ln.strip()
                for ln in m_cap.group(1).splitlines()
                if ln.strip() and not ln.strip().startswith("- **")
            ]
            if cap_lines:
                first_line = cap_lines[0]
                if len(first_line) > 125:
                    warnings.append(
                        f"publish.md: IG Reels first line is {len(first_line)} chars "
                        "(exceeds ~125-char '...more' fold)."
                    )
                else:
                    notes.append(
                        f"publish.md: IG Reels first-line hook fits fold ({len(first_line)}/125 chars)."
                    )
            else:
                notes.append("publish.md: Instagram Reels caption not filled in yet.")


def check_episode_state(
    path: Path, warnings: list[str], errors: list[str], notes: list[str]
) -> None:
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as ex:
        errors.append(f"episode_state.json: Invalid JSON ({ex})")
        return

    if not isinstance(state, dict):
        errors.append("episode_state.json: Top-level value must be a JSON object.")
        return

    required_keys = ("episode_id", "series", "character_anchors", "budget", "shots")
    missing = [k for k in required_keys if k not in state]
    if missing:
        errors.append(f"episode_state.json: Missing required key(s): {', '.join(missing)}")
        return

    anchors = state["character_anchors"]
    if not isinstance(anchors, dict):
        errors.append("episode_state.json: 'character_anchors' must be an object.")
        return

    shots = state["shots"]
    if not isinstance(shots, list):
        errors.append("episode_state.json: 'shots' must be an array.")
        return

    repo_root = Path(__file__).resolve().parent.parent
    for key, rel_path in anchors.items():
        anchor_path = Path(str(rel_path))
        if not anchor_path.is_absolute():
            anchor_path = repo_root / anchor_path
        if not anchor_path.exists():
            warnings.append(
                f"episode_state.json: character anchor '{key}' missing on disk -> {rel_path}"
            )

    had_shot_error = False
    for idx, shot in enumerate(shots):
        if not isinstance(shot, dict) or not shot.get("shot_id"):
            errors.append(f"episode_state.json: shots[{idx}] must be an object with 'shot_id'.")
            had_shot_error = True
            continue
        shot_chars = shot.get("characters", [])
        if not isinstance(shot_chars, list):
            errors.append(
                f"episode_state.json: shot '{shot['shot_id']}' 'characters' must be an array."
            )
            had_shot_error = True
            continue
        unknown = [c for c in shot_chars if c not in anchors]
        if unknown:
            errors.append(
                f"episode_state.json: shot '{shot['shot_id']}' references unknown "
                f"character anchor(s): {', '.join(map(str, unknown))}"
            )
            had_shot_error = True

    if not had_shot_error:
        stage = state.get("stage", "unknown")
        notes.append(
            f"episode_state.json: OK ({len(shots)} shot(s), {len(anchors)} anchor(s), stage='{stage}')"
        )


def main() -> int:
    args = parse_args()
    target = args.target

    if not target.exists():
        print(f"ERROR: target not found: {target}", file=sys.stderr)
        return 1

    warnings: list[str] = []
    errors: list[str] = []
    notes: list[str] = []

    if target.is_dir():
        script_file = target / "script.md"
        publish_file = target / "publish.md"
        if script_file.exists():
            check_script(script_file, warnings, errors, notes)
        else:
            errors.append(f"Missing script.md in {target}")
        if publish_file.exists():
            check_publish(publish_file, warnings, notes)
        state_file = target / "episode_state.json"
        if state_file.exists():
            check_episode_state(state_file, warnings, errors, notes)
    else:
        if target.name.lower() == "publish.md":
            check_publish(target, warnings, notes)
        else:
            check_script(target, warnings, errors, notes)

    print(f"=== Lint Report: {target} ===")
    for n in notes:
        print(f"  [INFO] {n}")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERR ] {e}")

    if not errors and not warnings:
        print("Result: CLEAN")
    elif errors:
        print(f"Result: FAILED ({len(errors)} error(s), {len(warnings)} warning(s))")
    else:
        print(f"Result: PASS WITH WARNINGS ({len(warnings)} warning(s))")

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
