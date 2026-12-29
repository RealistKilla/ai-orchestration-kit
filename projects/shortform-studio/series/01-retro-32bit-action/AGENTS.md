# Series 01 Rules — Retro 32-Bit Action

These rules extend the root `AGENTS.md` for all episodes inside `series/01-retro-32bit-action/`.

## Aesthetic Lock (1995–1998 32-Bit Console Era)
- Target **PlayStation 1 / Sega Saturn / early 3D DOS** aesthetics: low polygon counts, visible polygon seams, chunky pixelated textures (`128–256px` diffuse maps), affine texture warping, vertex jitter, baked/flat shading, heavy distance fog, limited color depth.
- **Strictly reject modern glossy AI polish**: no photorealistic skin pores, no ray-traced reflections, no buttery 60fps cinematic bokeh.
- Degrade every raw AI clip with the post-production crunch pass (`scripts/ps1_crush.py` or equivalent CapCut/DaVinci nearest-neighbor + posterize + CRT scanlines).

## Pacing & Format
- **Target length:** `15–35 seconds` (high-replay seamless loop preferred).
- **Cuts:** every `1.5–3.5 seconds` — match beat drops, weapon reloads, muzzle flashes, or door breaches.
- **Safe zones:** keep retro HUD overlays (ammo, HP, red target-lock, radar) inside the 9:16 safe corridor (`top 14%–bottom 78%`, `left 6%–right 85%`) so YouTube/Instagram icons don't overlap them.

## Creative Homage Guardrail
- Channel the gritty vibe, camera energy, and industrial mood of classic 90s action (*Doom*, *The Punisher*, *Terminator*) using **original/parody low-poly characters, names, and environments** — avoid direct trademarked logo copying or ripping copyrighted commercial game assets/music.

## Series Skills to Pair With Root Skills
- `retro32-visual-prompts` — 9:16 Midjourney / Flux / ComfyUI / Blender PSX keyframes
- `retro32-video-motion` — Kling AI / Veo 3 / Runway / Wan I2V motion prompts
- `retro32-post-and-audio` — Nearest-neighbor crunch pass, CRT overlays, bitcrushed voice & 16-bit SFX
