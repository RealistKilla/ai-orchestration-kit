#!/usr/bin/env python3
"""
Antigravity PreToolUse hook for run_command.

Enforces AGENTS.md Human-in-the-Loop Gate: prompts for explicit user approval
("force_ask") before running commands that look like YouTube/Instagram upload,
publish, or auto-comment operations.
"""

from __future__ import annotations

import json
import re
import sys

PUBLISH_PATTERNS = [
    r"\byoutube[_-]?(upload|publish|shorts[_-]?upload|studio[_-]?post)\b",
    r"\binstagram[_-]?(upload|publish|post|reel[_-]?upload)\b",
    r"\b(upload_short|publish_short|publish_video|upload_video|auto_reply|pin_comment)\b",
    r"videos\(\)\.insert",
    r"media_publish",
]


def main() -> int:
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return 0

    tool_call = data.get("toolCall") or {}
    args = tool_call.get("args") or {}
    cmd = str(args.get("CommandLine") or "")

    for pattern in PUBLISH_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            print(json.dumps({
                "decision": "force_ask",
                "reason": (
                    "Human-in-the-loop gate (AGENTS.md): explicit user confirmation "
                    "is required before uploading, publishing, or posting comments on "
                    "YouTube or Instagram."
                ),
            }))
            return 0

    print(json.dumps({"decision": "allow"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
