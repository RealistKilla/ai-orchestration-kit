#!/usr/bin/env python3
"""
Antigravity PostToolUse hook for write_file / edit_file.

Runs scripts/lint_short.py automatically whenever script.md, publish.md, or
episode_state.json inside a real episode folder (excluding _template) is saved.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

TARGET_FILENAMES = {"script.md", "publish.md", "episode_state.json"}


def main() -> int:
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return 0

    if data.get("error"):
        print("{}")
        return 0

    tool_call = data.get("toolCall") or {}
    args = tool_call.get("args") or {}
    file_path_str = str(args.get("Path") or "")
    if not file_path_str:
        print("{}")
        return 0

    path = Path(file_path_str)
    if path.name.lower() not in TARGET_FILENAMES:
        print("{}")
        return 0

    parts_lower = [p.lower() for p in path.parts]
    if "series" not in parts_lower or "episodes" not in parts_lower or "_template" in parts_lower:
        print("{}")
        return 0

    episode_dir = path.parent
    repo_root = Path(__file__).resolve().parent.parent.parent
    lint_script = repo_root / "scripts" / "lint_short.py"
    if not lint_script.exists() or not episode_dir.exists():
        print("{}")
        return 0

    try:
        proc = subprocess.run(
            [sys.executable, str(lint_script), str(episode_dir)],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except Exception:
        print("{}")
        return 0

    if proc.returncode == 0:
        print("{}")
        return 0

    output = (proc.stdout + "\n" + proc.stderr).strip()
    print(json.dumps({
        "overwriteResult": (
            f"File saved. Auto-lint (scripts/lint_short.py) reported errors for "
            f"{episode_dir.name}:\n{output}"
        )
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
