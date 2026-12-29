# Resources & Reference Breakdown

## 1. Reference Instagram Reel (`DhEnGplxgY9`)
- **URL:** https://www.instagram.com/reels/DhEnGplxgY9/
- **Creator:** `@pedrambuilds` (`PedramAI`)
- **Concept:** Setting up an AI coding agent with **12 modular YouTube skills** to run a channel end-to-end:
  1. `Script` — full script drafting
  2. `Hook` — retention-focused opening hooks
  3. `Title` — 10 title options from 30 proven formulas
  4. `Thumbnail` — 3 testable thumbnail concepts
  5. `Shorts` — cutting long videos into 5 Shorts
  6. `SEO` — descriptions, chapters, metadata
  7. `Reply` — drafting comment replies
  8. `Retention` — checking YouTube Studio via browser connector to find the exact second viewers leave and fixing it in the next script
  9. `Ideas` — generating video concepts
  10. `Stats` — tracking channel metrics
  11. `Plan` — content planning
  12. `Humanizer` — removing robotic AI tone
- **Visual Style of the Reel itself:** 9:16 dark-mode 3D voxel/cube motion graphics, bold two-tone top headline overlays (white + coral-red), synchronized white lower captions, rapid particle transitions.
- **Note:** The comment section on that Reel requires Instagram login; no hidden setup guide URL was visible publicly beyond the description and the open-source repos below.

## 2. Related Open-Source Agent Skill Repositories
These public GitHub repositories implement the same modular `SKILL.md` pattern and are worth inspecting if you want extra templates, linters, or ideas:
- `https://github.com/Jakeschincariol/youtube-agent-skill` — 11 MIT-licensed YouTube skills with hook formulas, title/thumbnail pairing lint, EDL helpers, and retention analysis.
- `https://github.com/nessalazne/youtube-agent-skill` — 12-skill fork tailored for terminal YouTube workflows.
- `https://github.com/AgriciDaniel/claude-youtube` — Large YouTube audit, SEO, retention block, and Shorts optimization toolkit.
- `https://github.com/sergebulaev/youtube-skills` — High-CTR titles, SEO descriptions, retention hooks, and multi-format planning skills.
- `https://github.com/nicojunk/claude-ig` — Instagram Reels skill suite featuring hook scoring, captions, and safe-zone layout workflows.

## 3. Current Creator Tool Stacks (YouTube Shorts & IG Reels)

### Image / Keyframe Generation (Start Image-to-Video!)
Generating a strong 9:16 static keyframe first gives far tighter style and character consistency than raw text-to-video.
- **Midjourney (v6 / v7):** Best for dialing in PS1 textures (`--style raw --ar 9:16`) and bold cartoon caricatures with `--cref` (character reference) and `--sref` (style reference).
- **Flux / ComfyUI (local or cloud):** Best for strict layout lock via ControlNet (Depth/Canny), PS1/cartoon LoRAs, and IP-Adapter style transfer.
- **Blender (optional for Series 1):** Quick decimated low-poly blockout + flat nearest-neighbor textures rendered at low res gives zero-hallucination geometry to feed into I2V.

### Video / Motion Generation
Match the model to the shot type instead of forcing one tool for everything:
- **Kling AI:** Strongest for I2V mechanical/rigid motion (Series 1 PS1 clips with low-to-moderate motion so geometry stays chunky) and character consistency (`Elements`, start/end frames, lip-sync for Series 2).
- **Google Veo 3 / 3.1:** Great atmospheric tracking shots, physics-heavy gags (explosions, vehicle chaos), and native synchronized environmental SFX/dialogue.
- **Runway (Gen-4 / Act-One):** Strong subject/style references and expressive performance-driven lip-sync for talking cartoon caricatures.
- **Wan (open-weight):** Fast iteration and batch testing for stylized 9:16 action beats.

### Voice & Audio Design
- **Chatterbox by Resemble AI (local, open-source):** [`resemble-ai/chatterbox`](https://github.com/resemble-ai/chatterbox) — expressive zero-shot TTS & voice cloning with `exaggeration` / `cfg_weight` control (great for hyped cartoon voices and deadpan contrast).
- **VoiceStudio (local desktop studio):** [`debpalash/VoiceStudio`](https://github.com/debpalash/VoiceStudio) — fully local open-source voice-synthesis studio for voice cloning, voice design, dubbing, transcription, and multi-engine model management.
- **Bitcrushing (Series 1):** Downsample voice/SFX to `11025–16000 Hz` or apply an `acrusher`/bitcrusher filter so audio matches compressed 32-bit console hardware.

### Editing, Overlays & Packaging
- **CapCut / DaVinci Resolve / Premiere Pro:** Stitch 3–5s clips into tight 15–45s edits (cuts every 1.5–3s), add bold yellow-outlined or two-tone safe-zone captions, HUD overlays, CRT/VHS scanlines, and audio mix.
- **FFmpeg (optional CLI post-pass for Series 1):** Used by `series/01-retro-32bit-action/scripts/ps1_crush.py`.

## 4. Local Setup: Installing FFmpeg (Windows)
`ffmpeg` was not detected during project scaffolding. To enable `ps1_crush.py`:
```powershell
winget install Gyan.FFmpeg
```
Restart your terminal and confirm with:
```powershell
ffmpeg -version
```

## 5. Connecting YouTube Studio Analytics
For the `short-retention` feedback loop described in `@pedrambuilds`'s Reel:
1. Either export your retention curve CSV from **YouTube Studio → Analytics → Video → Engagement → Audience retention → See more → Export**, and run `python scripts/analyze_retention.py <file.csv>`.
2. Or open YouTube Studio in a browser session connected to your AI coding agent and ask it to read the exact second viewers drop off, match it against `script.md`, and append concrete fix rules into `series/<name>/analytics/learnings.md`.
