---
name: retro32-post-and-audio
description: >-
  Guides the post-production "anti-slop" PS1 crunch pass (using
  scripts/ps1_crush.py or CapCut/DaVinci), CRT/scanline overlays, retro HUD
  safe-zone placement, and 16-bit/bitcrushed sound design for
  series/01-retro-32bit-action. Use during editing and final export.
---

# Retro 32-Bit Post-Production & Audio

This step is what separates authentic viral PS1 Shorts from generic glossy AI clips.

## 1. The "Anti-Slop" Downscale → Nearest-Neighbor Trick
AI generators output smooth HD pixels. Crush them back down, then scale up with **hard edges**:

### Automated CLI (Recommended when FFmpeg is installed)
```powershell
python series/01-retro-32bit-action/scripts/ps1_crush.py assets/raw/clip01.mp4 assets/exports/clip01_ps1.mp4
```
Flags you can tune:
- `--fps 15` for extra choppy vintage console timing (default `18`).
- `--low-width 180 --low-height 320` for chunkier pixels (default `216x384`).
- `--no-scanlines` if you prefer overlaying your own CRT texture in CapCut/DaVinci.
- `--no-audio-crush` if you already bitcrushed audio inside your DAW/editor.

*(If `ffmpeg` is missing, run `winget install Gyan.FFmpeg` and restart the terminal.)*

### Manual Editor Alternative (CapCut / DaVinci Resolve / Premiere)
1. Nest/export clip at `240p` or `360p` vertical.
2. Scale back up to `1080×1920` using **Nearest-Neighbor** (disable Bilinear/Optical Flow/Denoise).
3. Add **Posterize / Color Quantize** gently + subtle **CRT scanlines** + tiny **RGB chromatic aberration** (`1–2px`).
4. Lower timeline or clip cadence to `15–20 fps`.

## 2. Retro HUD & Captions (Safe Zone Only)
Keep every graphic inside `top 14%–bottom 78%`, `left 6%–right 85%`:
- Minimal chunky pixel font (`HP 100`, `AMMO 04`, `TARGET LOCKED`, flashing red `WARN`).
- Keep captions minimal (`2–5 words` max, bold pixel or condensed retro sans with thick black outline).

## 3. Retro Console Sound Design (Huge Retention Driver)
Clean modern movie audio breaks the PS1 illusion instantly.
- **Voiceover (Chatterbox / VoiceStudio):** Export gravelly clipped line → high-pass `200–250 Hz`, low-pass `6–6.5 kHz`, downsample to **`11025–16000 Hz`**, light bitcrush (`8-bit`).
- **SFX Stack:** Layer crunchy 16-bit shotgun/reload clicks, metallic stomps, industrial piston hisses, low-fi explosion pops, retro UI bleeps, and a faint CRT electrical hum underneath.
- **Music Bed:** Dark dungeon synth, industrial pulse, or MIDI-style thrash riff ducked `-8 dB` under SFX/VO.
- **Loop Tail:** Leave zero dead silence at the end; match-cut reverb or explosion straight into `0.0s`.
