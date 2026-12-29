#!/usr/bin/env python3
"""
Zero-dependency Python wrapper around the official `gemini-api` CLI for
Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`) and the Voices API.

`gemini-3.8-flash-tts` is available FREE on the Gemini API Free Tier (and ~$0.00225/10s
on Paid Tier), making it ideal for locked recurring cast voices and narrator tracks.

Subcommands:
  - speak          Single-speaker or two-speaker synthesis to 24 kHz mono WAV.
  - create-voice   Create a persistent prompted voice_<id> via `gemini-api voices create`.
  - list-voices    List custom and prebuilt voices via `gemini-api voices list`.
  - render-episode Parse <episode_dir>/audio-voice.md and synthesize per-shot WAV lines.

Usage:
    python scripts/gemini_tts_client.py speak \
        --text "Tariff this charger!" --voice Kore --style "loud bombastic cartoon" \
        --output path/to/s01_redline.wav --dry-run
    python scripts/gemini_tts_client.py render-episode \
        series/02-gta-satire-cartoon/episodes/ep001-charger-standoff --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_TTS_MODEL = "gemini-3.8-flash-tts"

# Default prebuilt voice assignments for Series 2 (Sunburn County) cast.
# Override with custom `voice_<id>` entries via episode_state.json["voice_cast"] or --voice-map.
DEFAULT_VOICE_CAST: dict[str, str] = {
    "captain_redline": "Orus",
    "redline": "Orus",
    "manifesto_max": "Puck",
    "max": "Puck",
    "brenda": "Leda",
    "rex_blitzer": "Fenrir",
    "rex": "Fenrir",
    "announcer": "Charon",
    "narrator": "Charon",
}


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


def _parse_json_stdout(text: str) -> dict[str, Any] | list[Any] | None:
    s = (text or "").strip()
    if not s:
        return None
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        for line in reversed(s.splitlines()):
            line = line.strip()
            if line.startswith("{") and line.endswith("}"):
                try:
                    return json.loads(line)
                except json.JSONDecodeError:
                    continue
    return None


def _parse_start_sec(val: str) -> float:
    m = re.search(r"(\d+(?:\.\d+)?)", str(val))
    return float(m.group(1)) if m else 0.0


def parse_audio_voice_md(path: Path) -> list[dict[str, Any]]:
    """Parse markdown checklist table in audio-voice.md into structured cues."""
    if not path.exists():
        return []
    cues: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s.startswith("|") or "---" in s:
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) < 5 or cols[0].lower() == "time":
            continue
        time_s = _parse_start_sec(cols[0])
        character = re.sub(r"[^a-z0-9]+", "_", cols[1].strip().lower()).strip("_") or "vo"
        style = ""
        if len(cols) >= 6:
            # 6+ cols: Time | Character | Voice Profile | Exag/CFG | Exact Line | Emotion / Delivery Note
            raw_line = cols[4].strip()
            style = cols[5].strip()
        else:
            # 5 cols: Time | Character | Voice Profile | Exact Line | Emotion / Delivery Note
            raw_line = cols[3].strip()
            style = cols[4].strip() if len(cols) > 4 else ""
        clean_line = raw_line.strip().strip('"').strip("'").strip()
        if not clean_line:
            continue
        cues.append({
            "time_sec": time_s,
            "character": character,
            "text": clean_line,
            "style": style,
        })
    return cues


def match_cues_to_shots(
    shots: list[dict[str, Any]],
    cues: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    mapping: dict[str, list[dict[str, Any]]] = {s["shot_id"]: [] for s in shots}
    windows: list[tuple[str, float, float]] = []
    for s in shots:
        tr = str(s.get("time_range", ""))
        m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*s?\s*$", tr)
        if m:
            windows.append((s["shot_id"], float(m.group(1)), float(m.group(2))))
        else:
            windows.append((s["shot_id"], 0.0, 999.0))

    for cue in cues:
        t = cue["time_sec"]
        placed = False
        for sid, t0, t1 in windows:
            if t0 <= t < t1:
                mapping[sid].append(cue)
                placed = True
                break
        if not placed and windows:
            mapping[windows[-1][0]].append(cue)
    return mapping


def _run_tts(
    exe: str,
    text: str,
    output: Path,
    model: str,
    voice: str | None,
    style: str | None,
    voice_prompt: str | None,
    multi_speaker: str | None,
    language: str | None,
    dry_run: bool,
) -> tuple[int, dict[str, Any]]:
    if not dry_run:
        output.parent.mkdir(parents=True, exist_ok=True)

    cmd: list[str] = [
        exe,
        "tts",
        text,
        "-m",
        model,
        "--out",
        str(output),
        "-o",
        "json",
    ]
    if multi_speaker:
        cmd.extend(["--multi-speaker", multi_speaker])
    elif voice_prompt:
        cmd.extend(["--voice-prompt", voice_prompt])
    elif voice:
        cmd.extend(["--voice", voice])

    if style:
        cmd.extend(["--style", style])
    if language:
        cmd.extend(["--language", language])
    if dry_run:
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
    payload: dict[str, Any] = {
        "status": "dry_run" if (dry_run and proc.returncode == 0) else ("ok" if proc.returncode == 0 else "error"),
        "model": model,
        "voice": None if (multi_speaker or voice_prompt) else voice,
        "multi_speaker": multi_speaker,
        "style": style,
        "output": str(output),
        "cli_command": cmd,
        "cli_response": parsed if parsed is not None else proc.stdout.strip(),
    }
    if proc.returncode != 0:
        payload["exit_code"] = proc.returncode
        payload["error"] = err_parsed if err_parsed is not None else (proc.stderr.strip() or proc.stdout.strip())
    return proc.returncode, payload


def cmd_speak(args: argparse.Namespace) -> int:
    exe = find_gemini_api()
    if not exe:
        print(json.dumps({"status": "error", "error": "gemini-api CLI not found."}, indent=2), file=sys.stderr)
        return 1

    rc, payload = _run_tts(
        exe=exe,
        text=args.text,
        output=Path(args.output).resolve(),
        model=args.model,
        voice=args.voice,
        style=args.style,
        voice_prompt=args.voice_prompt,
        multi_speaker=args.multi_speaker,
        language=args.language,
        dry_run=args.dry_run,
    )
    stream = sys.stdout if rc == 0 else sys.stderr
    print(json.dumps(payload, indent=2), file=stream)
    return rc


def cmd_create_voice(args: argparse.Namespace) -> int:
    exe = find_gemini_api()
    if not exe:
        print(json.dumps({"status": "error", "error": "gemini-api CLI not found."}, indent=2), file=sys.stderr)
        return 1

    voice_spec = {
        "type": "prompted",
        "prompted": {
            "input": args.description,
        },
    }
    cmd = [
        exe,
        "voices",
        "create",
        "--store=true",
        "--voice",
        json.dumps(voice_spec),
        "-o",
        "json",
    ]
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
    out = {
        "status": "dry_run" if (args.dry_run and proc.returncode == 0) else ("ok" if proc.returncode == 0 else "error"),
        "description": args.description,
        "cli_command": cmd,
        "cli_response": parsed if parsed is not None else proc.stdout.strip(),
    }
    if proc.returncode != 0:
        out["exit_code"] = proc.returncode
        out["error"] = err_parsed if err_parsed is not None else (proc.stderr.strip() or proc.stdout.strip())
        print(json.dumps(out, indent=2), file=sys.stderr)
        return proc.returncode
    print(json.dumps(out, indent=2))
    return 0


def cmd_list_voices(args: argparse.Namespace) -> int:
    exe = find_gemini_api()
    if not exe:
        print(json.dumps({"status": "error", "error": "gemini-api CLI not found."}, indent=2), file=sys.stderr)
        return 1

    cmd = [exe, "voices", "list", "-o", "json"]
    if args.language_code:
        cmd.extend(["--language-code", json.dumps([args.language_code])])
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
    out = {
        "status": "dry_run" if (args.dry_run and proc.returncode == 0) else ("ok" if proc.returncode == 0 else "error"),
        "language_code": args.language_code,
        "cli_response": parsed if parsed is not None else proc.stdout.strip(),
    }
    if proc.returncode != 0:
        out["exit_code"] = proc.returncode
        out["error"] = err_parsed if err_parsed is not None else (proc.stderr.strip() or proc.stdout.strip())
        print(json.dumps(out, indent=2), file=sys.stderr)
        return proc.returncode
    print(json.dumps(out, indent=2))
    return 0


def cmd_render_episode(args: argparse.Namespace) -> int:
    exe = find_gemini_api()
    if not exe:
        print(json.dumps({"status": "error", "error": "gemini-api CLI not found."}, indent=2), file=sys.stderr)
        return 1

    ep_dir = Path(args.episode_dir).resolve()
    state_path = ep_dir / "episode_state.json"
    audio_md = ep_dir / "audio-voice.md"
    if not state_path.exists():
        print(json.dumps({"status": "error", "error": f"episode_state.json not found in {ep_dir}"}), file=sys.stderr)
        return 1
    if not audio_md.exists():
        print(json.dumps({"status": "error", "error": f"audio-voice.md not found in {ep_dir}"}), file=sys.stderr)
        return 1

    state = json.loads(state_path.read_text(encoding="utf-8"))
    voice_cast: dict[str, str] = dict(DEFAULT_VOICE_CAST)
    if isinstance(state.get("voice_cast"), dict):
        for k, v in state["voice_cast"].items():
            voice_cast[str(k).lower()] = str(v)
    if args.voice_map:
        vm_path = Path(args.voice_map).resolve()
        custom = json.loads(vm_path.read_text(encoding="utf-8"))
        for k, v in custom.items():
            voice_cast[str(k).lower()] = str(v)

    shots = state.get("shots", [])
    cues = parse_audio_voice_md(audio_md)
    shot_cues = match_cues_to_shots(shots, cues)
    audio_dir = ep_dir / "assets" / "audio"
    if not args.dry_run:
        audio_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    for s in shots:
        sid = s["shot_id"]
        lines = shot_cues.get(sid, [])
        for idx, cue in enumerate(lines):
            suffix = f"_{idx + 1}" if len(lines) > 1 else ""
            wav_path = audio_dir / f"{sid}_{cue['character']}{suffix}.wav"
            voice = voice_cast.get(cue["character"], args.default_voice)
            if not args.dry_run and not args.force and wav_path.exists() and wav_path.stat().st_size > 0:
                results.append({
                    "shot_id": sid,
                    "character": cue["character"],
                    "voice": voice,
                    "output": str(wav_path),
                    "status": "reused",
                })
                continue

            rc, payload = _run_tts(
                exe=exe,
                text=cue["text"],
                output=wav_path,
                model=args.model,
                voice=voice,
                style=cue["style"] or None,
                voice_prompt=None,
                multi_speaker=None,
                language=args.language,
                dry_run=args.dry_run,
            )
            if rc != 0:
                print(json.dumps({
                    "status": "error",
                    "failed_shot": sid,
                    "detail": payload,
                }, indent=2), file=sys.stderr)
                return rc
            results.append({
                "shot_id": sid,
                "character": cue["character"],
                "voice": voice,
                "style": cue["style"],
                "text": cue["text"],
                "output": str(wav_path),
                "status": payload["status"],
            })

    print(json.dumps({
        "status": "dry_run" if args.dry_run else "ok",
        "episode_id": state.get("episode_id"),
        "model": args.model,
        "lines_count": len(results),
        "lines": results,
    }, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gemini 3.8 Flash TTS & Voices client wrapping the official gemini-api CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_speak = sub.add_parser("speak", help="Synthesize single- or two-speaker WAV speech.")
    p_speak.add_argument("--text", required=True, help="Verbatim text to speak.")
    p_speak.add_argument("--output", required=True, help="Output WAV file path.")
    p_speak.add_argument("--model", default=DEFAULT_TTS_MODEL, help=f"TTS model (default: {DEFAULT_TTS_MODEL}).")
    p_speak.add_argument("--voice", default="Kore", help="Prebuilt voice name or custom voice_<id>.")
    p_speak.add_argument("--style", default=None, help="Delivery style/emotion direction.")
    p_speak.add_argument("--voice-prompt", default=None, help="Inline custom voice design description.")
    p_speak.add_argument("--multi-speaker", default=None, help='Two-speaker map, e.g. "Alice=Kore,Bob=Puck".')
    p_speak.add_argument("--language", default=None, help="Optional BCP-47 language code hint (e.g. en-US).")
    p_speak.add_argument("--dry-run", action="store_true", help="Preview request offline without API call.")
    p_speak.set_defaults(func=cmd_speak)

    p_create = sub.add_parser("create-voice", help="Create a persistent custom voice_<id>.")
    p_create.add_argument("--description", required=True, help="Natural-language voice description.")
    p_create.add_argument("--dry-run", action="store_true", help="Preview request offline without API call.")
    p_create.set_defaults(func=cmd_create_voice)

    p_list = sub.add_parser("list-voices", help="List custom and prebuilt voices.")
    p_list.add_argument("--language-code", default="en-US", help="BCP-47 language code filter (default: en-US).")
    p_list.add_argument("--dry-run", action="store_true", help="Preview request offline without API call.")
    p_list.set_defaults(func=cmd_list_voices)

    p_ep = sub.add_parser("render-episode", help="Synthesize all dialogue lines in <episode_dir>/audio-voice.md.")
    p_ep.add_argument("episode_dir", help="Episode directory containing episode_state.json and audio-voice.md.")
    p_ep.add_argument("--model", default=DEFAULT_TTS_MODEL, help=f"TTS model (default: {DEFAULT_TTS_MODEL}).")
    p_ep.add_argument("--default-voice", default="Kore", help="Fallback voice for unmapped characters.")
    p_ep.add_argument("--voice-map", default=None, help="Optional JSON file mapping character keys to voice names/IDs.")
    p_ep.add_argument("--language", default="en-US", help="BCP-47 language code hint (default: en-US).")
    p_ep.add_argument("--force", action="store_true", help="Regenerate existing WAV files.")
    p_ep.add_argument("--dry-run", action="store_true", help="Preview all synthesis calls offline.")
    p_ep.set_defaults(func=cmd_render_episode)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as ex:
        print(json.dumps({"status": "error", "error": str(ex)}, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
