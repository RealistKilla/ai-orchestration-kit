#!/usr/bin/env python3
"""
Thin, zero-dependency Python wrapper around the official `gemini-api` CLI
for Gemini Omni 1.2 Flash (`gemini-omni-1.2-flash`) video + native audio generation.

Handles:
  - Auto-discovery of `gemini-api.exe` on Windows/POSIX (including default installer path).
  - Natural-language binding of start frame, end frame, and up to 6 total reference images
    (no deprecated `<FIRST_FRAME>` / `<IMAGE_REF_N>` tags).
  - Merging `--duration` (via `--body '{"response_format":{"duration":"Ns"}}'`) and optional
    fallback `--task` (`generation_config.video_config.task`) with `gemini-api v0.8.0`.
  - Stateful conversational editing (`--mode edit --previous-interaction-id ...`) and
    multi-turn extension (`--mode extend --previous-interaction-id ...`).
  - Folding `--negative-prompt` and `--audio-prompt` into natural language (Omni has no
    separate negative_prompt parameter).
  - Cost estimation using official Gemini Omni 1.2 Flash standard per-second rates.
  - Normalized JSON stdout for Antigravity `run_workflow` scripts and `--dry-run`.

Usage:
    python scripts/gemini_omni_client.py health
    python scripts/gemini_omni_client.py generate \
        --prompt "Golf cart drifts into EV stall" \
        --start-frame path/to/s01_v1.jpg \
        --ref-image path/to/char_anchor.jpg \
        --aspect-ratio 9:16 --resolution 360p --duration 3 \
        --output path/to/s01_v1.mp4 --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_MODEL = "gemini-omni-1.2-flash"
MAX_INPUT_IMAGES = 6

# Official Gemini Omni 1.2 Flash Standard rates ($/sec of output video at $12/1M output tokens)
COST_PER_SEC_USD: dict[str, float] = {
    "360p": 0.023,
    "720p": 0.070,
    "1080p": 0.104,
    "4k": 0.209,
}

VALID_TASKS = (
    "text_to_video",
    "image_to_video",
    "reference_to_video",
    "edit",
    "extend",
)


def find_gemini_api() -> str | None:
    """Locate the `gemini-api` executable on PATH or standard install locations."""
    env_override = os.environ.get("GEMINI_API_CLI", "").strip()
    if env_override and Path(env_override).exists():
        return str(Path(env_override).resolve())

    found = shutil.which("gemini-api")
    if found:
        return found

    exe_name = "gemini-api.exe" if os.name == "nt" else "gemini-api"
    candidates: list[Path] = []
    if os.name == "nt":
        local_app = os.environ.get("LOCALAPPDATA", "")
        user_profile = os.environ.get("USERPROFILE", "")
        if local_app:
            candidates.append(Path(local_app) / "Programs" / "gemini-api" / exe_name)
        if user_profile:
            candidates.append(Path(user_profile) / ".local" / "bin" / exe_name)
            candidates.append(Path(user_profile) / "bin" / exe_name)
    else:
        home = Path.home()
        candidates.extend([
            home / ".local" / "bin" / exe_name,
            home / "bin" / exe_name,
            Path("/usr/local/bin") / exe_name,
        ])

    for cand in candidates:
        if cand.exists():
            return str(cand.resolve())
    return None


def estimate_cost_usd(duration_sec: int, resolution: str) -> float:
    """Estimate Omni 1.2 Flash output video cost in USD (rounded to 3 decimals)."""
    rate = COST_PER_SEC_USD.get(resolution.lower(), COST_PER_SEC_USD["720p"])
    return round(max(0, int(duration_sec)) * rate, 3)


def clamp_duration(duration_sec: int, two_frame_or_extend: bool) -> int:
    """Clamp clip length to Omni 1.2 Flash limits (3-10s for 2-frame/extend, else 3-15s)."""
    max_s = 10 if two_frame_or_extend else 15
    return max(3, min(max_s, int(duration_sec)))


def _dedupe_images(
    start_frame: str | None,
    end_frame: str | None,
    ref_images: list[str],
) -> tuple[Path | None, Path | None, list[Path], list[Path]]:
    """Resolve, validate existence, deduplicate, and cap total input images at 6."""
    start_path: Path | None = None
    end_path: Path | None = None
    refs: list[Path] = []
    ordered: list[Path] = []
    seen: set[str] = set()

    def add_unique(p_str: str, label: str) -> Path:
        p = Path(p_str).resolve()
        if not p.exists():
            raise FileNotFoundError(f"{label} not found: {p}")
        return p

    if start_frame:
        start_path = add_unique(start_frame, "start_frame")
        key = os.path.normcase(str(start_path))
        seen.add(key)
        ordered.append(start_path)

    if end_frame:
        if not start_path:
            raise ValueError("--end-frame requires --start-frame.")
        end_path = add_unique(end_frame, "end_frame")
        # Allow identical start+end frame intentionally for seamless loop interpolation!
        ordered.append(end_path)
        seen.add(os.path.normcase(str(end_path)))

    for raw_ref in ref_images:
        if len(ordered) >= MAX_INPUT_IMAGES:
            break
        rp = add_unique(raw_ref, "ref_image")
        key = os.path.normcase(str(rp))
        if key in seen:
            continue
        seen.add(key)
        refs.append(rp)
        ordered.append(rp)

    return start_path, end_path, refs, ordered


def build_prompt(
    base_prompt: str,
    start_path: Path | None,
    end_path: Path | None,
    refs: list[Path],
    mode: str,
    negative_prompt: str | None,
    audio_prompt: str | None,
    previous_interaction_id: str | None,
) -> str:
    """Assemble a clean natural-language prompt binding input images by order."""
    parts: list[str] = []

    if mode == "edit" and previous_interaction_id:
        parts.append(base_prompt.strip())
        if "keep everything else the same" not in base_prompt.lower():
            parts.append("Keep everything else the same.")
    elif mode == "extend" and previous_interaction_id:
        if not base_prompt.lower().lstrip().startswith("extend"):
            parts.append(f"Extend this video smoothly: {base_prompt.strip()}")
        else:
            parts.append(base_prompt.strip())
        if refs:
            parts.append(
                "Use the provided reference image(s) only for character identity and visual style consistency."
            )
    else:
        # Natural-language image binding (no deprecated <FIRST_FRAME>/<IMAGE_REF_N> tags).
        if start_path and end_path:
            if os.path.normcase(str(start_path)) == os.path.normcase(str(end_path)):
                binding = "Use the first and second images as both the starting frame and the final frame for a seamless loop."
            else:
                binding = "Use the first image as the starting frame and the second image as the final frame."
            if refs:
                if len(refs) == 1:
                    binding += " Use image 3 as a character and style reference rather than a literal frame."
                else:
                    binding += f" Use images 3 to {2 + len(refs)} as character and style references rather than literal frames."
            parts.append(binding)
        elif start_path:
            binding = "Use the first image as the starting frame."
            if refs:
                if len(refs) == 1:
                    binding += " Use the remaining reference image only for character identity and visual style consistency."
                else:
                    binding += " Use the remaining reference images only for character identity and visual style consistency."
            parts.append(binding)
        elif refs:
            if len(refs) == 1:
                parts.append("Use the provided image as a character and environment reference.")
            else:
                parts.append("Use the provided images as character and environment references.")

        parts.append(base_prompt.strip())

    if audio_prompt and audio_prompt.strip():
        ap = audio_prompt.strip()
        if not ap.lower().startswith("audio:"):
            parts.append(f"Audio: {ap}")
        else:
            parts.append(ap)

    if negative_prompt and negative_prompt.strip():
        neg = negative_prompt.strip()
        if not neg.lower().startswith("avoid:"):
            parts.append(f"Avoid: {neg}.")
        else:
            parts.append(neg)

    return " ".join(p for p in parts if p).strip()


def _parse_json_stdout(text: str) -> dict[str, Any] | list[Any] | None:
    s = (text or "").strip()
    if not s:
        return None
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        # Try last JSON line in case of status log lines before JSON output
        for line in reversed(s.splitlines()):
            line = line.strip()
            if line.startswith("{") and line.endswith("}"):
                try:
                    return json.loads(line)
                except json.JSONDecodeError:
                    continue
    return None


def cmd_health(_args: argparse.Namespace) -> int:
    exe = find_gemini_api()
    if not exe:
        print(json.dumps({
            "status": "missing",
            "binary": None,
            "version": None,
            "auth_configured": False,
            "whoami": None,
            "hint": "Install via: iwr -useb https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.ps1 | iex",
        }, indent=2))
        return 1

    ver_proc = subprocess.run(
        [exe, "version"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    version = ver_proc.stdout.strip() or ver_proc.stderr.strip()

    who_proc = subprocess.run(
        [exe, "whoami", "-o", "json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    whoami_parsed = _parse_json_stdout(who_proc.stdout) or _parse_json_stdout(who_proc.stderr)
    auth_ok = False
    if isinstance(whoami_parsed, dict):
        creds = whoami_parsed.get("credentials")
        if isinstance(creds, dict):
            api_src = (creds.get("api-key") or {}).get("source", "unset")
            tok_src = (creds.get("access-token") or {}).get("source", "unset")
            auth_ok = (api_src not in ("", "unset", None)) or (tok_src not in ("", "unset", None))
        elif whoami_parsed.get("authenticated") is True or whoami_parsed.get("source"):
            auth_ok = True
    elif who_proc.returncode == 0:
        auth_ok = False

    print(json.dumps({
        "status": "ok",
        "binary": exe,
        "version": version,
        "auth_configured": auth_ok,
        "whoami": whoami_parsed if whoami_parsed is not None else (who_proc.stdout.strip() or who_proc.stderr.strip()),
    }, indent=2))
    return 0


def cmd_generate(args: argparse.Namespace) -> int:
    exe = find_gemini_api()
    if not exe:
        print(json.dumps({
            "status": "error",
            "error": "gemini-api CLI not found. Install it or set GEMINI_API_CLI.",
        }, indent=2), file=sys.stderr)
        return 1

    start_path, end_path, refs, ordered_images = _dedupe_images(
        args.start_frame,
        args.end_frame,
        list(args.ref_image or []),
    )

    is_extend_or_two_frame = bool(end_path) or (args.mode == "extend" and bool(args.previous_interaction_id))
    duration_sec = clamp_duration(args.duration, two_frame_or_extend=is_extend_or_two_frame)
    resolution = args.resolution.lower()
    est_cost = estimate_cost_usd(duration_sec, resolution)

    final_prompt = build_prompt(
        base_prompt=args.prompt,
        start_path=start_path,
        end_path=end_path,
        refs=refs,
        mode=args.mode,
        negative_prompt=args.negative_prompt,
        audio_prompt=args.audio_prompt,
        previous_interaction_id=args.previous_interaction_id,
    )

    out_path = Path(args.output).resolve()
    if not args.dry_run:
        out_path.parent.mkdir(parents=True, exist_ok=True)

    # Merge duration (and optional fallback task) via --body (gemini-api v0.8.0 deep-merges nested keys)
    body_payload: dict[str, Any] = {
        "response_format": {
            "duration": f"{duration_sec}s",
        }
    }
    if args.task:
        body_payload["generation_config"] = {
            "video_config": {
                "task": args.task,
            }
        }

    cmd: list[str] = [
        exe,
        "video",
        final_prompt,
        "-m",
        args.model,
        "--aspect-ratio",
        args.aspect_ratio,
        "--resolution",
        resolution,
        "--body",
        json.dumps(body_payload),
        "--out",
        str(out_path),
        "-o",
        "json",
    ]

    if args.previous_interaction_id:
        cmd.extend(["--previous-interaction-id", args.previous_interaction_id])

    for img_path in ordered_images:
        cmd.extend(["-i", str(img_path)])

    if args.poll_timeout:
        cmd.extend(["--poll-timeout", args.poll_timeout])

    if args.dry_run:
        cmd.append("--dry-run")

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )

    parsed = _parse_json_stdout(proc.stdout)
    err_parsed = _parse_json_stdout(proc.stderr)

    if proc.returncode != 0:
        print(json.dumps({
            "status": "error",
            "exit_code": proc.returncode,
            "model": args.model,
            "resolution": resolution,
            "aspect_ratio": args.aspect_ratio,
            "duration_sec": duration_sec,
            "estimated_cost_usd": est_cost,
            "output": str(out_path),
            "cli_command": cmd,
            "error": err_parsed if err_parsed is not None else (proc.stderr.strip() or proc.stdout.strip()),
        }, indent=2), file=sys.stderr)
        return proc.returncode

    interaction_id: str | None = None
    if isinstance(parsed, dict):
        interaction_id = parsed.get("response_id") or parsed.get("id") or parsed.get("interaction_id")

    result = {
        "status": "dry_run" if args.dry_run else "ok",
        "model": args.model,
        "resolution": resolution,
        "aspect_ratio": args.aspect_ratio,
        "duration_sec": duration_sec,
        "estimated_cost_usd": est_cost,
        "output": str(out_path),
        "interaction_id": interaction_id,
        "input_images": [str(p) for p in ordered_images],
        "prompt": final_prompt,
        "cli_command": cmd,
        "cli_response": parsed if parsed is not None else proc.stdout.strip(),
    }
    print(json.dumps(result, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gemini Omni 1.2 Flash client wrapping the official gemini-api CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_health = sub.add_parser("health", help="Check gemini-api binary, version, and auth state.")
    p_health.set_defaults(func=cmd_health)

    p_gen = sub.add_parser("generate", help="Generate, edit, or extend a video clip via Omni 1.2 Flash.")
    p_gen.add_argument("--prompt", required=True, help="Motion/scene prompt text.")
    p_gen.add_argument("--output", required=True, help="Target output MP4 path.")
    p_gen.add_argument("--model", default=DEFAULT_MODEL, help=f"Model ID (default: {DEFAULT_MODEL}).")
    p_gen.add_argument("--aspect-ratio", default="9:16", choices=("9:16", "16:9"), help="Output aspect ratio.")
    p_gen.add_argument(
        "--resolution",
        default="720p",
        choices=("360p", "720p", "1080p", "4k"),
        help="Output resolution tier (default: 720p).",
    )
    p_gen.add_argument(
        "--duration",
        type=int,
        default=5,
        help="Clip duration in integer seconds (3-15s standard, clamped to 3-10s for 2-frame/extend).",
    )
    p_gen.add_argument("--start-frame", default=None, help="Starting keyframe image path.")
    p_gen.add_argument("--end-frame", default=None, help="Ending keyframe image path (requires --start-frame).")
    p_gen.add_argument(
        "--ref-image",
        action="append",
        default=[],
        help="Character/style reference image path (repeatable; total inputs capped at 6).",
    )
    p_gen.add_argument(
        "--previous-interaction-id",
        default=None,
        help="Previous Omni interaction ID for stateful edit or multi-turn extension.",
    )
    p_gen.add_argument(
        "--mode",
        default="auto",
        choices=("auto", "edit", "extend"),
        help="Natural-language binding mode (default: auto).",
    )
    p_gen.add_argument(
        "--negative-prompt",
        default=None,
        help="Avoidance cues folded into natural language (Omni has no separate negative_prompt field).",
    )
    p_gen.add_argument(
        "--audio-prompt",
        default=None,
        help="Optional native audio direction (speech, SFX, music).",
    )
    p_gen.add_argument(
        "--task",
        default=None,
        choices=VALID_TASKS,
        help="Fallback-only video_config.task override.",
    )
    p_gen.add_argument(
        "--poll-timeout",
        default=None,
        help="Optional Go duration polling timeout (e.g. 5m, 10m).",
    )
    p_gen.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview the HTTP request offline via gemini-api --dry-run.",
    )
    p_gen.set_defaults(func=cmd_generate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except (FileNotFoundError, ValueError) as ex:
        print(json.dumps({"status": "error", "error": str(ex)}, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
