#!/usr/bin/env python3
"""
Apply an authentic PS1 / 32-bit "anti-slop" degradation pass to a vertical AI video clip.

Workflow:
1. Downscale to authentic retro vertical resolution (default 216x384).
2. Drop frame rate (default 18 fps) for choppy 1990s hardware motion.
3. Optional subtle color/contrast punch and CRT scanline grid.
4. Upscale back to 1080x1920 with nearest-neighbor scaling so pixel edges stay razor-sharp.
5. Downsample + bitcrush audio (if an audio stream is present) to 16 kHz / 8-bit console grit.

Requires FFmpeg (`winget install Gyan.FFmpeg` on Windows).
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Crunch a modern AI clip into 9:16 PS1/32-bit low-poly retro video."
    )
    parser.add_argument("input", type=Path, help="Input video file (e.g., raw Kling/Veo clip)")
    parser.add_argument("output", type=Path, help="Output video file (e.g., clip_ps1.mp4)")
    parser.add_argument(
        "--low-width",
        type=int,
        default=216,
        help="Intermediate retro width before nearest-neighbor upscale (default: 216).",
    )
    parser.add_argument(
        "--low-height",
        type=int,
        default=384,
        help="Intermediate retro height before nearest-neighbor upscale (default: 384).",
    )
    parser.add_argument(
        "--out-width",
        type=int,
        default=1080,
        help="Final vertical output width (default: 1080).",
    )
    parser.add_argument(
        "--out-height",
        type=int,
        default=1920,
        help="Final vertical output height (default: 1920).",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=18,
        help="Target retro frame rate (default: 18; try 15 for extra choppy PS1 feel).",
    )
    parser.add_argument(
        "--audio-rate",
        type=int,
        default=16000,
        help="Audio resample rate in Hz for compressed console audio (default: 16000).",
    )
    parser.add_argument(
        "--no-scanlines",
        action="store_true",
        help="Disable subtle horizontal CRT scanline overlay.",
    )
    parser.add_argument(
        "--no-audio-crush",
        action="store_true",
        help="Keep original audio without console bitcrushing/resampling.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the FFmpeg command without executing it.",
    )
    return parser.parse_args()


def build_video_filter(args: argparse.Namespace) -> str:
    filters = [
        f"fps={args.fps}",
        # Fit cleanly inside vertical 9:16 retro canvas without stretching
        f"scale={args.low_width}:{args.low_height}:force_original_aspect_ratio=increase:flags=neighbor",
        f"crop={args.low_width}:{args.low_height}",
        # Slight vintage CRT contrast/saturation bump + gentle quantization look
        "eq=contrast=1.12:saturation=0.92:brightness=-0.02",
        "format=rgb555le,format=rgb24",
        # Nearest-neighbor upscale back to full vertical HD for razor-sharp chunky pixels
        f"scale={args.out_width}:{args.out_height}:flags=neighbor",
    ]
    if not args.no_scanlines:
        # Subtle dark horizontal scanline every 4 px at full 1080x1920 resolution
        filters.append("drawgrid=width=0:height=4:thickness=1:color=black@0.22")
    filters.append("format=yuv420p")
    return ",".join(filters)


def main() -> int:
    args = parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg and not args.dry_run:
        print(
            "ERROR: ffmpeg was not found on PATH.\n"
            "Install it on Windows with:\n"
            "  winget install Gyan.FFmpeg\n"
            "Then restart your terminal and re-run this script.",
            file=sys.stderr,
        )
        return 1

    if not args.dry_run and not args.input.exists():
        print(f"ERROR: Input file does not exist: {args.input}", file=sys.stderr)
        return 1

    vf = build_video_filter(args)
    cmd = [
        ffmpeg or "ffmpeg",
        "-y",
        "-i",
        str(args.input),
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-movflags",
        "+faststart",
    ]

    if args.no_audio_crush:
        cmd += ["-c:a", "copy"]
    else:
        af = (
            f"highpass=f=200,"
            f"lowpass=f=6500,"
            f"aresample={args.audio_rate},"
            f"acrusher=level_in=1:level_out=1:bits=8:mode=log:aa=1,"
            f"aresample=48000"
        )
        cmd += ["-af", af, "-c:a", "aac", "-b:a", "128k"]

    cmd.append(str(args.output))

    print("FFmpeg command:")
    print(" ", " ".join(f'"{c}"' if " " in c else c for c in cmd))

    if args.dry_run:
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"ERROR: FFmpeg exited with code {result.returncode}", file=sys.stderr)
        return result.returncode

    print(f"Done! Retro 32-bit clip written to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
