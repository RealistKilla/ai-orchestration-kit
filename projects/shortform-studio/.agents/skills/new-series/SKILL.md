---
name: new-series
description: >-
  Scaffolds a brand-new Shorts/Reels series folder under series/ with its own
  AGENTS.md, SERIES_BIBLE.md, VOICE.md, episode template, analytics log, and
  auto-registered series-specific skills in .agents/skills.json. Use when the
  user wants to launch a new video series or concept lane.
---

# Launch a New Series

Create a self-contained series directory that plugs cleanly into all 12 shared `short-*` skills.

## Workflow
1. **Gather 3 Basics** from the user (ask only if missing):
   - **Slug**: lowercase hyphenated (e.g., `cyber-noir`, `analog-horror`)
   - **Display Title**: human-readable title (e.g., `Cyber Noir Micro-Thrillers`)
   - **Core Vibe & Tools**: visual aesthetic, target duration, preferred AI tools
2. **Run the Scaffolder**:
   ```powershell
   python scripts/new_series.py <slug> "<Display Title>" --description "<one-line summary>"
   ```
   Use `--dry-run` first if you want to preview created paths and the `.agents/skills.json` update.
3. **Customize the New Series**:
   - Fill out `series/<NN>-<slug>/AGENTS.md` (format rules, guardrails, tone).
   - Fill out `series/<NN>-<slug>/SERIES_BIBLE.md` (visual pillars, recurring cast/world, escalation/loop rules).
   - Fill out `series/<NN>-<slug>/VOICE.md` (spoken rhythm, banned phrases, audio delivery).
   - Expand `series/<NN>-<slug>/.agents/skills/<slug>-production/SKILL.md` (or split into 2–3 focused skills: prompts, motion, audio/post).
4. **Verify Discovery**:
   - Confirm `.agents/skills.json` contains `"series/<NN>-<slug>/.agents/skills"`.
   - Confirm every new `SKILL.md` has valid YAML frontmatter with `name` matching its directory name.
5. **Scaffold Pilot Episode** (optional):
   ```powershell
   python scripts/new_episode.py <NN>-<slug> pilot-test
   ```
