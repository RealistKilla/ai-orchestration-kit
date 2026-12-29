---
name: short-plan
description: >-
  Creates weekly or monthly batch production schedules across one or more
  series, tracks episode pipeline stages (idea to published), and coordinates
  batch asset generation. Use when the user asks to plan a posting schedule,
  organize a batch shoot/render session, or check episode status.
---

# Short-Form Production Planner

Batch production keeps quality high and prevents burnout on YouTube Shorts and Instagram Reels.

## Pipeline Stages
Track each episode in its `brief.md` using one of these states:
`idea → scripted → linted → assets → animated → edited → packaged → published`

## Workflow
1. **Inspect Existing Episodes**: Check `series/*/episodes/` (ignoring `_template/`) and summarize current statuses.
2. **Build a Batch Calendar** (default 2–4 weeks) matching the user's capacity:
   - Alternate series so the feed stays fresh (e.g., Tue/Fri `01-retro-32bit-action`, Wed/Sat `02-gta-satire-cartoon`).
   - Group similar work together: write 3–5 scripts on Day 1, generate all keyframes on Day 2, run I2V motion on Day 3, assemble/audio/export on Day 4.
3. **Scaffold Approved Episodes**:
   ```powershell
   python scripts/new_episode.py <series-folder> <episode-slug>
   ```
4. **Output Table**:
   `| Publish Date | Series | Episode | Format/Length | Stage | Next Action |`

## Pacing Guardrail
Do not schedule more episodes than can pass `short-humanizer`, `scripts/lint_short.py`, and manual review. One sharp Short beats five rushed filler clips.
