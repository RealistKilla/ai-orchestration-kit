# Shortform Studio

A modular AI-assisted production studio for **YouTube Shorts** and **Instagram Reels**. Each series lives in its own folder with dedicated style/workflow skills, bibles, episode templates, and analytics logs — all powered by a shared set of 12+1 short-form growth & production skills.

Inspired by the **12 YouTube Skills** workflow (`Script`, `Hook`, `Title`, `Thumbnail`, `Shorts`, `SEO`, `Reply`, `Retention`, `Ideas`, `Stats`, `Plan`, `Humanizer`) popularized on Instagram and open-source YouTube/IG agent skill packs. See [`docs/RESOURCES.md`](docs/RESOURCES.md) for full details and links, and [`AGENTIC_ORCHESTRATION.md`](AGENTIC_ORCHESTRATION.md) for the Antigravity-native orchestrator + subagent loop blueprint for consistent clips.

## Directory Layout

```text
shortform-studio/
├── AGENTS.md                        # Root studio rules (9:16 safe zones, quality gates)
├── AGENTIC_ORCHESTRATION.md         # Antigravity orchestrator + subagent loop blueprint
├── PIPELINE_README.md               # Local Blender MCP + ComfyUI Wan 2.1 VACE guide (RTX 5070)
├── start_comfyui.bat                # One-click ComfyUI launcher (default smart VRAM)
├── start_chatterbox.bat             # One-click Resemble AI Chatterbox Gradio launcher
├── .agents/
│   ├── hooks.json                   # PreToolUse publish gate, PostToolUse auto-lint, Stop guard
│   ├── skills.json                  # Auto-registers series-specific skill folders
│   └── skills/                      # 13 shared platform skills (short-*, new-series)
├── docs/
│   └── RESOURCES.md                 # Reference Reel breakdown, repos, tools, FFmpeg setup
├── scripts/
│   ├── new_series.py                # Scaffold a new series + register its skills
│   ├── new_episode.py               # Scaffold the next numbered episode in a series
│   ├── lint_short.py                # Check hook, duration, AI clichés, title, IG fold & episode_state.json
│   ├── extract_last_frame.py        # FFmpeg last-frame extractor for sequential clip chaining
│   ├── comfyui_client.py            # Stdlib HTTP client for local ComfyUI Wan 2.1 VACE renders
│   ├── tts_chatterbox.py            # Local Resemble AI Chatterbox TTS CLI wrapper
│   ├── analyze_retention.py         # Diagnose YT/IG retention CSV drop-off timestamps
│   ├── hooks/                       # Hook scripts called by .agents/hooks.json
│   └── sync_claude_skills.ps1       # Mirror all skills into .claude/skills/ for Claude Code
├── workflows/
│   ├── episode_keyframe_loop.py     # Antigravity run_workflow keyframe consistency loop
│   └── episode_video_loop.py        # Antigravity run_workflow sequential Wan 2.1 VACE loop
└── series/
    ├── _template/                   # Blueprint used by scripts/new_series.py
    ├── 01-retro-32bit-action/       # Low-poly 32-bit PS1 Doom / Punisher / Terminator shorts
    │   ├── .agents/skills/          # retro32-visual-prompts, retro32-video-motion, retro32-post-and-audio
    │   ├── scripts/ps1_crush.py     # FFmpeg "anti-slop" PS1 downscale/nearest-neighbor crusher
    │   └── episodes/_template/
    └── 02-gta-satire-cartoon/       # GTA-TV caricature satire action cartoon shorts
        ├── .agents/skills/          # gtasatire-episode-writer, gtasatire-character-style, gtasatire-animation-voice
        └── episodes/_template/
```

## Quick Start

### 1. Create a new episode
```powershell
python scripts/new_episode.py 01-retro-32bit-action foundry-breach
python scripts/new_episode.py 02-gta-satire-cartoon gas-station-debate
```

### 2. Lint a script, publish package & `episode_state.json` before generating clips
```powershell
python scripts/lint_short.py series/01-retro-32bit-action/episodes/ep001-foundry-breach
```

### 2b. Run the Phase 1 keyframe consistency loop (Antigravity `run_workflow`)
After filling shot `characters` and `keyframe_prompt` entries in the episode's `episode_state.json`, ask Antigravity to execute [`workflows/episode_keyframe_loop.py`](workflows/episode_keyframe_loop.py) via `run_workflow`:
- Dry-run check first: `Args={"episode_dir": "series/01-retro-32bit-action/episodes/ep001-foundry-breach", "dry_run": true}`
- Full loop: `Args={"episode_dir": "series/01-retro-32bit-action/episodes/ep001-foundry-breach"}` (optional: `shots`, `batch_size`, `force`)

### 3. Add a brand-new series later
```powershell
python scripts/new_series.py cyber-noir-detective "Cyber Noir Detective" --description "Rainy 1980s synth-noir micro-thrillers"
```
This creates `series/03-cyber-noir-detective/`, populates its starter skill folder, and registers it in `.agents/skills.json` automatically.

### 4. Apply the PS1 "anti-slop" crunch pass (Series 1)
First install FFmpeg if needed:
```powershell
winget install Gyan.FFmpeg
```
Then crunch any raw AI clip into authentic 32-bit retro vertical video:
```powershell
python series/01-retro-32bit-action/scripts/ps1_crush.py input.mp4 output_ps1.mp4
```

### 5. Analyze audience retention data
Export a retention CSV from YouTube Studio (or build one from Instagram Insights) and run:
```powershell
python scripts/analyze_retention.py path/to/retention.csv
```
Or ask your agent using the `short-retention` skill to inspect YouTube Studio in the browser and write the fix directly into the series' next-episode rules.

### 6. Using these skills in Claude Code too
Antigravity automatically discovers `.agents/skills/` and `.agents/skills.json`. If you also use Claude Code, run:
```powershell
.\scripts\sync_claude_skills.ps1
```
This mirrors all root and series skills into `.claude/skills/` (gitignored).

## Shared Skills (12 + 1)

| Skill | Purpose |
|---|---|
| `short-ideas` | Generate ranked Shorts/Reels concepts with high-share angles |
| `short-plan` | Batch schedules & episode pipeline tracking |
| `short-hook` | Engineer & score 0–3s visual + verbal hooks (100-pt rubric) |
| `short-script` | Dual-track 9:16 beat sheet with pattern interrupts & loops |
| `short-humanizer` | Strip AI clichés & match the active series `VOICE.md` |
| `short-title` | 10 titles from 30 proven formulas (mobile-safe length) |
| `short-thumbnail` | 3 A/B testable cover-frame concepts (IG 4:5 grid safe) |
| `short-seo-captions` | YT Shorts SEO + IG Reels 125-char fold captions & hashtags |
| `short-repurpose` | Slice arcs/compilations into 3–5 standalone Shorts/Reels |
| `short-retention` | Diagnose drop-off seconds & patch next script rules |
| `short-stats` | Log & analyze KPIs in each series' `analytics/stats-log.csv` |
| `short-reply` | Draft pinned comments, debate replies & Part 2 briefs |
| `new-series` | Guided workflow to spin up a new series folder & skills |

## Series Included

1. **`01-retro-32bit-action`** — Gritty 1995–1998 PS1/32-bit low-poly action homages (Doom corridors, Punisher vigilante streets, Terminator industrial foundries) with `retro32-*` skills and `ps1_crush.py`.
2. **`02-gta-satire-cartoon`** — Equal-opportunity GTA-TV style caricature satire (exaggerated partisan tropes colliding in absurd high-energy cartoon action) with `gtasatire-*` skills and monetization/safety guardrails.
