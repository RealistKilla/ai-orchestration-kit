#!/usr/bin/env python3
"""
Antigravity Stop hook (disabled by default in .agents/hooks.json).

Checks if an active episode batch (stage in {"keyframes", "video"}) still has
pending shots with non-empty prompts. Guards against infinite loops by checking
continuationActive and terminationReason before requesting continuation.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ACTIVE_STAGES = {"keyframes", "video"}


def main() -> int:
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        print(json.dumps({"decision": "stop"}))
        return 0

    # Infinite-loop guard: never continue if already continuing or stopped abnormally.
    if data.get("continuationActive") or data.get("terminationReason") != "NO_TOOL_CALL":
        print(json.dumps({"decision": "stop"}))
        return 0

    repo_root = Path(__file__).resolve().parent.parent.parent
    pending_summary: list[str] = []

    for state_file in sorted(repo_root.glob("series/*/episodes/*/episode_state.json")):
        if "_template" in state_file.parts:
            continue
        try:
            state = json.loads(state_file.read_text(encoding="utf-8-sig"))
        except Exception:
            continue
        stage = str(state.get("stage", "")).lower()
        if stage not in ACTIVE_STAGES:
            continue
        shots = state.get("shots") or []
        pending_ids = [
            s.get("shot_id", "?")
            for s in shots
            if isinstance(s, dict)
            and s.get("status") == "pending"
            and str(s.get("keyframe_prompt") or s.get("motion_prompt") or "").strip()
        ]
        if pending_ids:
            ep_id = state.get("episode_id", state_file.parent.name)
            pending_summary.append(f"{ep_id} (stage={stage}): {', '.join(pending_ids)}")

    if pending_summary:
        print(json.dumps({
            "decision": "continue",
            "reason": (
                "Active batch still has pending shots in episode_state.json: "
                + "; ".join(pending_summary)
                + ". Finish or mark needs_human_review before stopping."
            ),
        }))
        return 0

    print(json.dumps({"decision": "stop"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
