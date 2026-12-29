#!/usr/bin/env python3
"""
Extract the final frame of a video clip using FFmpeg for sequential shot chaining.

Usage:
    python scripts/extract_last_frame.py input.mp4 output_last_frame.png
    python scripts/extract_last_frame.py input.mp4 output.png --offset 0.1
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_ffmpeg_binary(name: str = "ffmpeg") -> str | None:
    exe_name = f"{name}.exe" if os.name == "nt" else name
    found = shutil.which(name)
    if found:
        return found
    if os.name == "nt":
        local_app = Path(os.environ.get("LOCALAPPDATA", ""))
        winget_link = local_app / "Microsoft" / "WinGet" / "Links" / exe_name
        if winget_link.exists():
            return str(winget_link)
        pkg_root = local_app / "Microsoft" / "WinGet" / "Packages"
        if pkg_root.exists():
            for match in sorted(pkg_root.glob(f"Gyan.FFmpeg*/**/bin/{exe_name}"), reverse=True):
                if match.exists():
                    return str(match)
    return None


def _run_extract(ffmpeg: str, input_path: Path, output_path: Path, offset: float) -> bool:
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-sseof",
        f"-{offset}",
        "-i",
        str(input_path),
        "-update",
        "1",
        "-frames:v",
        "1",
        "-y",
        str(output_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return proc.returncode == 0 and output_path.exists() and output_path.stat().st_size > 0


def _run_extract_fallback(ffmpeg: str, ffprobe: str | None, input_path: Path, output_path: Path) -> bool:
    # Fallback for very short clips where -sseof may return empty output.
    if ffprobe:
        probe = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-count_packets",
                "-show_entries",
                "stream=nb_read_packets",
                "-of",
                "csv=p=0",
                str(input_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        raw = probe.stdout.strip()
        if probe.returncode == 0 and raw.isdigit() and int(raw) > 0:
            last_idx = int(raw) - 1
            cmd = [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(input_path),
                "-vf",
                f"select=eq(n\\,{last_idx})",
                "-vframes",
                "1",
                "-update",
                "1",
                "-y",
                str(output_path),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if proc.returncode == 0 and output_path.exists() and output_path.stat().st_size > 0:
                return True

    # Final fallback: decode from start and overwrite until last frame.
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(input_path),
        "-vsync",
        "0",
        "-update",
        "1",
        "-y",
        str(output_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return proc.returncode == 0 and output_path.exists() and output_path.stat().st_size > 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract the last frame of a video via FFmpeg.")
    parser.add_argument("input_video", type=Path, help="Path to input video file.")
    parser.add_argument("output_image", type=Path, help="Path to output frame image (.png/.jpg).")
    parser.add_argument(
        "--offset",
        type=float,
        default=0.1,
        help="Seconds before EOF to seek via -sseof (default: 0.1).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = args.input_video.resolve()
    output_path = args.output_image.resolve()

    if not input_path.exists():
        print(f"ERROR: Input video not found: {input_path}", file=sys.stderr)
        return 1

    ffmpeg = find_ffmpeg_binary("ffmpeg")
    if not ffmpeg:
        print(
            "ERROR: ffmpeg not found on PATH or WinGet packages. Install via: winget install Gyan.FFmpeg",
            file=sys.stderr,
        )
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        output_path.unlink()

    offset = max(0.01, float(args.offset))
    ok = _run_extract(ffmpeg, input_path, output_path, offset)
    if not ok:
        ffprobe = find_ffmpeg_binary("ffprobe")
        ok = _run_extract_fallback(ffmpeg, ffprobe, input_path, output_path)

    if not ok:
        print(f"ERROR: Failed to extract last frame from {input_path}", file=sys.stderr)
        return 1

    print(str(output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
