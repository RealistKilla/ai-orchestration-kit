#!/usr/bin/env python3
"""
Local Chatterbox (Resemble AI) CLI wrapper for shortform-studio.

Automatically re-execs inside tools/chatterbox/venv when launched from another
Python environment, so you can invoke it directly from the studio root.

Usage:
    python scripts/tts_chatterbox.py --text "TARIFF THIS CHARGER!" --output assets/audio/s01_redline.wav --exaggeration 0.85 --cfg-weight 0.4
    python scripts/tts_chatterbox.py --text "Charger's been broke since 2019." --ref-audio ref_brenda.wav --output assets/audio/s05_brenda.wav --exaggeration 0.2 --cfg-weight 0.6
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHATTERBOX_VENV_PY = ROOT / "tools" / "chatterbox" / "venv" / ("Scripts" if os.name == "nt" else "bin") / ("python.exe" if os.name == "nt" else "python")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate local speech WAV via Resemble AI Chatterbox.")
    parser.add_argument("--text", required=True, help="Spoken line to synthesize.")
    parser.add_argument("--output", type=Path, required=True, help="Output WAV file path.")
    parser.add_argument("--ref-audio", type=Path, default=None, help="Optional reference audio prompt for voice cloning.")
    parser.add_argument("--exaggeration", type=float, default=0.5, help="Expressiveness (0.2 deadpan .. 0.9+ hyped).")
    parser.add_argument("--cfg-weight", type=float, default=0.5, help="Guidance/pacing weight (lower = faster/punchier).")
    parser.add_argument("--device", choices=("auto", "cuda", "cpu"), default="auto", help="Compute device (default: auto).")
    parser.add_argument("--_in-venv", action="store_true", help=argparse.SUPPRESS)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if not args._in_venv and CHATTERBOX_VENV_PY.exists():
        current = Path(sys.executable).resolve()
        target = CHATTERBOX_VENV_PY.resolve()
        if current != target:
            cmd = [str(target), str(Path(__file__).resolve()), *sys.argv[1:], "--_in-venv"]
            return subprocess.run(cmd, check=False).returncode

    try:
        import soundfile as sf
        import torch
        from chatterbox.tts import ChatterboxTTS
    except ImportError as ex:
        print(
            f"ERROR: Chatterbox dependencies not found ({ex}). "
            f"Expected venv at: {CHATTERBOX_VENV_PY}",
            file=sys.stderr,
        )
        return 1

    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"

    output_path = args.output.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    ref_str = None
    if args.ref_audio:
        ref_path = args.ref_audio.resolve()
        if not ref_path.exists():
            print(f"ERROR: Reference audio not found: {ref_path}", file=sys.stderr)
            return 1
        ref_str = str(ref_path)

    model = ChatterboxTTS.from_pretrained(device=device)
    kwargs: dict[str, object] = {
        "exaggeration": float(args.exaggeration),
        "cfg_weight": float(args.cfg_weight),
    }
    if ref_str:
        kwargs["audio_prompt_path"] = ref_str

    wav = model.generate(args.text, **kwargs)
    audio_np = wav.squeeze(0).detach().cpu().numpy()
    sf.write(str(output_path), audio_np, int(model.sr))
    print(str(output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
