#!/usr/bin/env python3
"""
Assemble approved episode video clips (from Gemini Omni 1.2 Flash or local ComfyUI)
into a final upload-ready 9:16 (1080x1920 @ 30fps, H.264 + AAC 48kHz stereo) MP4.

Audio modes:
  - native (default): Keep each clip's synchronized native audio track (48kHz stereo).
                      Falls back to silence if a clip has no audio stream.
  - tts:              Replace clip audio with per-shot WAV files in assets/audio/<shot_id>_*.wav.
  - hybrid:           Mix ducked native clip audio with assets/audio/<shot_id>_*.wav.

Usage:
    python scripts/assemble_episode.py series/02-gta-satire-cartoon/episodes/ep001-charger-standoff --dry-run
    python scripts/assemble_episode.py series/02-gta-satire-cartoon/episodes/ep001-charger-standoff --audio-mode native
    python scripts/assemble_episode.py <episode_dir> --audio-mode hybrid --include-unapproved
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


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


def probe_media(ffprobe: str | None, path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {"duration_sec": 0.0, "has_audio": False, "width": None, "height": None}
    if not ffprobe or not path.exists():
        return info

    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return info
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return info

    fmt = data.get("format") or {}
    if fmt.get("duration"):
        try:
            info["duration_sec"] = round(float(fmt["duration"]), 3)
        except (TypeError, ValueError):
            pass
    for st in data.get("streams") or []:
        ctype = st.get("codec_type")
        if ctype == "audio":
            info["has_audio"] = True
        elif ctype == "video" and info["width"] is None:
            info["width"] = st.get("width")
            info["height"] = st.get("height")
    return info


def resolve_ep_path(ep_dir: Path, raw: str | None) -> Path | None:
    if not raw:
        return None
    p = Path(raw)
    if p.is_absolute():
        return p.resolve()
    return (ep_dir / p).resolve()


def _concat_wavs(ffmpeg: str, wavs: list[Path], out_wav: Path) -> Path:
    if len(wavs) == 1:
        return wavs[0]
    list_file = out_wav.with_suffix(".txt")
    list_file.write_text(
        "\n".join(f"file '{w.as_posix()}'" for w in wavs) + "\n",
        encoding="utf-8",
    )
    proc = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-ar",
            "48000",
            "-ac",
            "2",
            "-y",
            str(out_wav),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0 or not out_wav.exists():
        raise RuntimeError(f"Failed merging WAV tracks: {proc.stderr.strip()}")
    return out_wav


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Assemble approved episode clips into a 1080x1920 @ 30fps final MP4."
    )
    parser.add_argument("episode_dir", type=Path, help="Episode directory containing episode_state.json.")
    parser.add_argument(
        "--audio-mode",
        default="native",
        choices=("native", "tts", "hybrid"),
        help="Audio strategy: native (Omni synced audio), tts (WAV voiceovers), hybrid (mix).",
    )
    parser.add_argument(
        "--native-volume",
        type=float,
        default=0.45,
        help="Native clip audio volume multiplier in hybrid mode (default: 0.45).",
    )
    parser.add_argument("--fps", type=int, default=30, help="Output framerate (default: 30).")
    parser.add_argument("--width", type=int, default=1080, help="Output width (default: 1080).")
    parser.add_argument("--height", type=int, default=1920, help="Output height (default: 1920).")
    parser.add_argument("--crf", type=int, default=20, help="H.264 CRF quality (default: 20).")
    parser.add_argument(
        "--include-unapproved",
        action="store_true",
        help="Include existing clips even if status != 'clip_approved' (rough cut).",
    )
    parser.add_argument("--output", type=Path, default=None, help="Output MP4 path override.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print assembly manifest JSON without encoding.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ep_dir = args.episode_dir.resolve()
    state_path = ep_dir / "episode_state.json"
    if not state_path.exists():
        print(json.dumps({"status": "error", "error": f"episode_state.json not found in {ep_dir}"}), file=sys.stderr)
        return 1

    ffmpeg = find_ffmpeg_bin("ffmpeg")
    ffprobe = find_ffmpeg_bin("ffprobe")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    shots: list[dict[str, Any]] = state.get("shots", [])
    audio_dir = ep_dir / "assets" / "audio"
    exports_dir = ep_dir / "assets" / "exports"
    output_mp4 = args.output.resolve() if args.output else (exports_dir / f"{state['episode_id']}_final.mp4")

    manifest_shots: list[dict[str, Any]] = []
    skipped_shots: list[dict[str, str]] = []
    selected: list[tuple[dict[str, Any], Path, list[Path], dict[str, Any]]] = []

    for s in shots:
        sid = s.get("shot_id", "unknown")
        status = s.get("status", "pending")
        clip_raw = s.get("crushed_clip_path") or s.get("clip_path")
        clip_path = resolve_ep_path(ep_dir, clip_raw)

        if not clip_path or not clip_path.exists():
            skipped_shots.append({"shot_id": sid, "reason": "missing_clip", "status": status})
            continue
        if not args.include_unapproved and status != "clip_approved":
            skipped_shots.append({"shot_id": sid, "reason": f"status_{status}", "status": status})
            continue

        wavs = sorted(audio_dir.glob(f"{sid}_*.wav")) if audio_dir.exists() else []
        media = probe_media(ffprobe, clip_path)
        selected.append((s, clip_path, wavs, media))
        manifest_shots.append({
            "shot_id": sid,
            "status": status,
            "clip_path": clip_path.relative_to(ep_dir).as_posix() if clip_path.is_relative_to(ep_dir) else str(clip_path),
            "duration_sec": media["duration_sec"],
            "resolution": f"{media['width']}x{media['height']}" if media["width"] else None,
            "has_native_audio": media["has_audio"],
            "tts_wavs": [
                w.relative_to(ep_dir).as_posix() if w.is_relative_to(ep_dir) else str(w)
                for w in wavs
            ],
        })

    if args.dry_run:
        print(json.dumps({
            "status": "dry_run",
            "episode_id": state.get("episode_id"),
            "audio_mode": args.audio_mode,
            "include_unapproved": args.include_unapproved,
            "target_resolution": f"{args.width}x{args.height}@{args.fps}fps",
            "output": str(output_mp4),
            "ffmpeg": ffmpeg,
            "ffprobe": ffprobe,
            "selected_count": len(selected),
            "estimated_total_duration_sec": round(sum(m["duration_sec"] for m in manifest_shots), 3),
            "shots": manifest_shots,
            "skipped": skipped_shots,
        }, indent=2))
        return 0

    if not ffmpeg:
        print(json.dumps({"status": "error", "error": "ffmpeg not found. Install via: winget install Gyan.FFmpeg"}), file=sys.stderr)
        return 1
    if not selected:
        print(json.dumps({
            "status": "error",
            "error": "No eligible clips to assemble (use --include-unapproved for rough cuts).",
            "skipped": skipped_shots,
        }, indent=2), file=sys.stderr)
        return 1

    exports_dir.mkdir(parents=True, exist_ok=True)
    vf = (
        f"scale={args.width}:{args.height}:force_original_aspect_ratio=increase,"
        f"crop={args.width}:{args.height},fps={args.fps},format=yuv420p"
    )

    with tempfile.TemporaryDirectory(prefix="sf_assemble_") as tmp:
        tmp_path = Path(tmp)
        normalized_segments: list[Path] = []

        for idx, (shot, clip_path, wavs, media) in enumerate(selected):
            sid = shot["shot_id"]
            seg_out = tmp_path / f"{idx:02d}_{sid}.mp4"
            dur = float(media["duration_sec"] or 0.0)
            has_native = bool(media["has_audio"])

            cmd: list[str] = [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(clip_path)]

            if args.audio_mode == "tts" and wavs:
                wav_in = _concat_wavs(ffmpeg, wavs, tmp_path / f"{sid}_tts.wav")
                cmd.extend(["-i", str(wav_in)])
                cmd.extend([
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", vf,
                    "-af", f"aresample=48000,apad" + (f"=whole_dur={dur:.3f}" if dur > 0 else ""),
                ])
                if dur > 0:
                    cmd.extend(["-t", f"{dur:.3f}"])
            elif args.audio_mode == "hybrid" and wavs and has_native:
                wav_in = _concat_wavs(ffmpeg, wavs, tmp_path / f"{sid}_tts.wav")
                cmd.extend(["-i", str(wav_in)])
                fc = (
                    f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={args.native_volume:.2f}[a0];"
                    f"[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
                    f"[a0][a1]amix=inputs=2:duration=longest:normalize=0[aout]"
                )
                cmd.extend([
                    "-filter_complex", fc,
                    "-map", "0:v:0", "-map", "[aout]",
                    "-vf", vf,
                ])
                if dur > 0:
                    cmd.extend(["-t", f"{dur:.3f}"])
            elif args.audio_mode == "hybrid" and wavs and not has_native:
                wav_in = _concat_wavs(ffmpeg, wavs, tmp_path / f"{sid}_tts.wav")
                cmd.extend(["-i", str(wav_in)])
                cmd.extend([
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", vf,
                    "-af", "aresample=48000",
                ])
                if dur > 0:
                    cmd.extend(["-t", f"{dur:.3f}"])
            elif has_native:
                cmd.extend([
                    "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", vf,
                    "-af", "aresample=48000",
                ])
            else:
                cmd.extend([
                    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", vf,
                    "-shortest",
                ])

            cmd.extend([
                "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf), "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
                "-y", str(seg_out),
            ])

            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
            if proc.returncode != 0 or not seg_out.exists():
                print(json.dumps({
                    "status": "error",
                    "failed_shot": sid,
                    "stderr": proc.stderr.strip(),
                }, indent=2), file=sys.stderr)
                return 1
            normalized_segments.append(seg_out)

        list_txt = tmp_path / "segments.txt"
        list_txt.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in normalized_segments) + "\n",
            encoding="utf-8",
        )
        cat_proc = subprocess.run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_txt),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                "-y",
                str(output_mp4),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if cat_proc.returncode != 0 or not output_mp4.exists():
            print(json.dumps({"status": "error", "error": cat_proc.stderr.strip()}, indent=2), file=sys.stderr)
            return 1

    final_media = probe_media(ffprobe, output_mp4)
    print(json.dumps({
        "status": "ok",
        "episode_id": state.get("episode_id"),
        "audio_mode": args.audio_mode,
        "output": str(output_mp4),
        "bytes": output_mp4.stat().st_size,
        "duration_sec": final_media["duration_sec"],
        "resolution": f"{final_media['width']}x{final_media['height']}" if final_media["width"] else f"{args.width}x{args.height}",
        "selected_count": len(selected),
        "shots": manifest_shots,
        "skipped": skipped_shots,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
