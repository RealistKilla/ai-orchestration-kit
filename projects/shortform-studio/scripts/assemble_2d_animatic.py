#!/usr/bin/env python3
"""
Assemble a voiced 9:16 (1080x1920 @ 30fps) 2D camera-motion animatic from an
episode's approved keyframes and local Resemble AI Chatterbox voice lines.

Reads:
  - <episode_dir>/episode_state.json (shots & approved keyframe_path)
  - <episode_dir>/audio-voice.md (Chatterbox lines table: Time, Character, Voice Profile, Exag/CFG, Line)

Outputs:
  - <episode_dir>/assets/audio/<shot_id>_<char>.wav
  - <episode_dir>/assets/exports/<episode_id>_animatic_preview.mp4

Usage:
    python scripts/assemble_2d_animatic.py series/02-gta-satire-cartoon/episodes/ep001-charger-standoff
    python scripts/assemble_2d_animatic.py <episode_dir> --force-tts --skip-tts
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TTS_SCRIPT = ROOT / "scripts" / "tts_chatterbox.py"

# Default motion styles tailored to shot energy (push_in, punch_zoom, hold, pull_out)
DEFAULT_MOTIONS = ["push_in", "punch_in", "drift_up", "shake_push", "static_hold", "pull_out"]


def find_ffmpeg_bin(name: str = "ffmpeg") -> str | None:
    exe_name = f"{name}.exe" if os.name == "nt" else name
    found = shutil.which(name)
    if found:
        return found
    if os.name == "nt":
        local_app = Path(os.environ.get("LOCALAPPDATA", ""))
        link = local_app / "Microsoft" / "WinGet" / "Links" / exe_name
        if link.exists():
            return str(link)
        pkg_root = local_app / "Microsoft" / "WinGet" / "Packages"
        if pkg_root.exists():
            for match in sorted(pkg_root.glob(f"Gyan.FFmpeg*/**/bin/{exe_name}"), reverse=True):
                if match.exists():
                    return str(match)
    return None


def get_audio_duration(ffprobe: str | None, wav_path: Path) -> float:
    if ffprobe and wav_path.exists():
        proc = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(wav_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        raw = proc.stdout.strip()
        if proc.returncode == 0 and raw:
            try:
                return float(raw)
            except ValueError:
                pass
    return 0.0


def parse_time_range(tr: str) -> float:
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*s?\s*$", str(tr))
    if m:
        return max(1.5, float(m.group(2)) - float(m.group(1)))
    return 3.0


def parse_start_sec(val: str) -> float:
    m = re.search(r"(\d+(?:\.\d+)?)", str(val))
    return float(m.group(1)) if m else 0.0


def parse_audio_voice_md(path: Path) -> list[dict[str, Any]]:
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
        time_s = parse_start_sec(cols[0])
        character = cols[1].strip()
        exag, cfg = 0.5, 0.5
        raw_line = cols[4].strip()
        # Handle both 6-col (with Exag/CFG) and 5-col tables
        if len(cols) >= 6:
            nums = re.findall(r"\d+(?:\.\d+)?", cols[3])
            if len(nums) >= 2:
                exag, cfg = float(nums[0]), float(nums[1])
            raw_line = cols[4].strip()
        else:
            raw_line = cols[3].strip()
        clean_line = raw_line.strip().strip('"').strip("'").strip()
        if not clean_line:
            continue
        cues.append({
            "time_sec": time_s,
            "character": re.sub(r"[^a-z0-9]+", "_", character.lower()).strip("_") or "vo",
            "exaggeration": exag,
            "cfg_weight": cfg,
            "text": clean_line,
        })
    return cues


def match_cues_to_shots(shots: list[dict[str, Any]], cues: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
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


def build_motion_filter(motion: str, frames: int, fps: int) -> str:
    # Upscale cleanly first to avoid zoompan integer-step jitter.
    base = "scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880"
    d = max(1, frames)
    if motion == "push_in":
        zp = f"zoompan=z='min(zoom+0.0016,1.16)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={d}:s=1080x1920:fps={fps}"
    elif motion == "punch_in":
        zp = f"zoompan=z='min(1.04+0.0022*on,1.22)':x='iw/2-(iw/zoom/2)':y='ih/2.3-(ih/zoom/2.3)':d={d}:s=1080x1920:fps={fps}"
    elif motion == "drift_up":
        zp = f"zoompan=z='1.12':x='iw/2-(iw/zoom/2)':y='max(0,(ih-ih/zoom)*(1-on/{d}))':d={d}:s=1080x1920:fps={fps}"
    elif motion == "shake_push":
        zp = (
            f"zoompan=z='min(1.06+0.0014*on,1.18)':"
            f"x='iw/2-(iw/zoom/2)+sin(on*1.9)*8':"
            f"y='ih/2-(ih/zoom/2)+cos(on*2.3)*6':"
            f"d={d}:s=1080x1920:fps={fps}"
        )
    elif motion == "pull_out":
        zp = f"zoompan=z='max(1.18-0.0018*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={d}:s=1080x1920:fps={fps}"
    else:  # static_hold (deadpan comedy cut)
        zp = f"zoompan=z='1.0':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={d}:s=1080x1920:fps={fps}"
    return f"{base},{zp},format=yuv420p"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Assemble a voiced 9:16 2D animatic preview.")
    parser.add_argument("episode_dir", type=Path, help="Episode directory path.")
    parser.add_argument("--fps", type=int, default=30, help="Output FPS (default: 30).")
    parser.add_argument("--min-shot-sec", type=float, default=2.2, help="Minimum shot duration (seconds).")
    parser.add_argument("--tail-pad-sec", type=float, default=0.35, help="Padding after spoken line (seconds).")
    parser.add_argument("--force-tts", action="store_true", help="Regenerate WAV lines even if present.")
    parser.add_argument("--skip-tts", action="store_true", help="Skip Chatterbox TTS synthesis.")
    parser.add_argument("--output", type=Path, default=None, help="Output MP4 path override.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ep_dir = args.episode_dir.resolve()
    state_path = ep_dir / "episode_state.json"
    if not state_path.exists():
        print(f"ERROR: episode_state.json not found in {ep_dir}", file=sys.stderr)
        return 1

    ffmpeg = find_ffmpeg_bin("ffmpeg")
    ffprobe = find_ffmpeg_bin("ffprobe")
    if not ffmpeg:
        print("ERROR: ffmpeg not found. Install via: winget install Gyan.FFmpeg", file=sys.stderr)
        return 1

    state = json.loads(state_path.read_text(encoding="utf-8"))
    shots: list[dict[str, Any]] = state.get("shots", [])
    cues = parse_audio_voice_md(ep_dir / "audio-voice.md")
    shot_cues = match_cues_to_shots(shots, cues)

    audio_dir = ep_dir / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    exports_dir = ep_dir / "assets" / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)

    output_mp4 = args.output.resolve() if args.output else (exports_dir / f"{state['episode_id']}_animatic_preview.mp4")

    # 1. Generate local Chatterbox voice lines
    wav_map: dict[str, list[Path]] = {s["shot_id"]: [] for s in shots}
    if not args.skip_tts:
        if not TTS_SCRIPT.exists():
            print(f"ERROR: Missing {TTS_SCRIPT}", file=sys.stderr)
            return 1
        for s in shots:
            sid = s["shot_id"]
            for idx, cue in enumerate(shot_cues.get(sid, [])):
                suffix = f"_{idx + 1}" if len(shot_cues[sid]) > 1 else ""
                wav_path = audio_dir / f"{sid}_{cue['character']}{suffix}.wav"
                if args.force_tts or not wav_path.exists() or wav_path.stat().st_size == 0:
                    print(f"[TTS] {sid} ({cue['character']}, exag={cue['exaggeration']}, cfg={cue['cfg_weight']}): {cue['text']}", flush=True)
                    cmd = [
                        sys.executable,
                        str(TTS_SCRIPT),
                        "--text",
                        cue["text"],
                        "--exaggeration",
                        str(cue["exaggeration"]),
                        "--cfg-weight",
                        str(cue["cfg_weight"]),
                        "--output",
                        str(wav_path),
                    ]
                    proc = subprocess.run(cmd, check=False)
                    if proc.returncode != 0 or not wav_path.exists():
                        print(f"ERROR: Chatterbox TTS failed for {sid}", file=sys.stderr)
                        return 1
                else:
                    print(f"[TTS] Reuse existing: {wav_path.name}", flush=True)
                wav_map[sid].append(wav_path)
    else:
        for s in shots:
            sid = s["shot_id"]
            for wav in sorted(audio_dir.glob(f"{sid}_*.wav")):
                wav_map[sid].append(wav)

    # 2. Render each 2D animated keyframe segment with synced audio
    with tempfile.TemporaryDirectory(prefix="sf_animatic_") as tmp:
        tmp_path = Path(tmp)
        segment_files: list[Path] = []
        manifest: list[dict[str, Any]] = []

        for idx, s in enumerate(shots):
            sid = s["shot_id"]
            kf_rel = s.get("keyframe_path") or s.get("best_candidate_path")
            if not kf_rel:
                print(f"WARNING: Skipping {sid} (no keyframe_path).", file=sys.stderr)
                continue
            kf_path = Path(kf_rel)
            if not kf_path.is_absolute():
                kf_path = (ep_dir / kf_path).resolve()
            if not kf_path.exists():
                print(f"WARNING: Skipping {sid} (missing file {kf_path}).", file=sys.stderr)
                continue

            wavs = wav_map.get(sid, [])
            audio_dur = sum(get_audio_duration(ffprobe, w) for w in wavs)
            base_dur = parse_time_range(s.get("time_range", ""))
            # Keep tight shorts pacing: fit voice line + pad, capped at script beat if shorter voice
            shot_dur = max(float(args.min_shot_sec), audio_dur + float(args.tail_pad_sec))
            if audio_dur == 0:
                shot_dur = max(float(args.min_shot_sec), min(base_dur, 4.0))

            n_frames = max(1, int(round(shot_dur * args.fps)))
            motion = DEFAULT_MOTIONS[idx % len(DEFAULT_MOTIONS)]
            vf = build_motion_filter(motion, n_frames, args.fps)

            seg_path = tmp_path / f"{idx:02d}_{sid}.mp4"
            if wavs:
                wav_in = wavs[0]
                if len(wavs) > 1:
                    concat_txt = tmp_path / f"{sid}_audio.txt"
                    concat_txt.write_text(
                        "\n".join(f"file '{w.as_posix()}'" for w in wavs) + "\n",
                        encoding="utf-8",
                    )
                    wav_in = tmp_path / f"{sid}_merged.wav"
                    subprocess.run(
                        [ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-y", str(wav_in)],
                        check=True,
                    )
                cmd = [
                    ffmpeg, "-hide_banner", "-loglevel", "error",
                    "-i", str(kf_path),
                    "-i", str(wav_in),
                    "-vf", vf,
                    "-af", f"aresample=48000,apad=whole_dur={shot_dur:.3f}",
                    "-t", f"{shot_dur:.3f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
                    "-y", str(seg_path),
                ]
            else:
                cmd = [
                    ffmpeg, "-hide_banner", "-loglevel", "error",
                    "-i", str(kf_path),
                    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-vf", vf,
                    "-t", f"{shot_dur:.3f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
                    "-y", str(seg_path),
                ]

            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if proc.returncode != 0 or not seg_path.exists():
                print(f"ERROR: Segment render failed for {sid}: {proc.stderr}", file=sys.stderr)
                return 1
            segment_files.append(seg_path)
            manifest.append({
                "shot_id": sid,
                "motion": motion,
                "duration_sec": round(shot_dur, 2),
                "audio_sec": round(audio_dur, 2),
                "wavs": [str(w.relative_to(ep_dir).as_posix()) for w in wavs],
            })
            print(f"[SEG] {sid}: {motion}, {shot_dur:.2f}s (audio={audio_dur:.2f}s)", flush=True)

        if not segment_files:
            print("ERROR: No segments rendered.", file=sys.stderr)
            return 1

        list_txt = tmp_path / "segments.txt"
        list_txt.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in segment_files) + "\n",
            encoding="utf-8",
        )
        cat_proc = subprocess.run(
            [
                ffmpeg, "-hide_banner", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", str(list_txt),
                "-c", "copy", "-movflags", "+faststart",
                "-y", str(output_mp4),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if cat_proc.returncode != 0 or not output_mp4.exists():
            print(f"ERROR: Final concat failed: {cat_proc.stderr}", file=sys.stderr)
            return 1

        total_dur = get_audio_duration(ffprobe, output_mp4)
        print(json.dumps({
            "status": "ok",
            "output": str(output_mp4),
            "bytes": output_mp4.stat().st_size,
            "total_duration_sec": round(total_dur, 2),
            "segments": manifest,
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
