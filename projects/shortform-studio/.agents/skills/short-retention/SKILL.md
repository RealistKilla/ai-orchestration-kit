---
name: short-retention
description: >-
  Analyzes YouTube Studio and Instagram Reels retention data (via exported CSV
  with scripts/analyze_retention.py or browser inspection), maps exact drop-off
  timestamps to script beats, and writes concrete rewrite rules into the
  series analytics/learnings.md for future episodes. Use when reviewing
  underperforming or published videos to fix drop-offs.
---

# Short-Form Retention Analyst

Turn retention curves into concrete script fixes — the core feedback loop that compounds channel growth.

## Input Options
1. **CSV Export (Preferred)**:
   Export from YouTube Studio (`Analytics → Video → Engagement → Audience retention → Export`) and run:
   ```powershell
   python scripts/analyze_retention.py <path-to-retention.csv>
   ```
2. **Browser / Studio Inspection**:
   When the user asks you to inspect YouTube Studio directly in a browser, read the retention curve timestamps, viewed-vs-swiped ratio, and exact second where the steepest drop occurs. *(Read-only! Never change settings or post without approval.)*

## Diagnosis Checklist
Correlate every drop-off timestamp against the episode's `script.md`:
- **0–3s Hook Leak (>25% drop / low "Stayed to Watch")**:
  - Was Frame 1 static, dark, slow, or text-free?
  - Was there a greeting, setup, or slow pan?
  - *Fix*: Start mid-action at `0.0s`, hit SFX immediately, add bold safe-zone hook text.
- **Mid-Video Cliff (>8% drop in one beat)**:
  - Did the scene linger >4s on one shot? Did dialogue over-explain the joke?
  - *Fix*: Cut 30% of that beat, insert pattern interrupt (zoom/cut/SFX stab).
- **Early Tail Drop (last 3–5s)**:
  - Did the video feel "finished" too early (slow outro, "thanks for watching")?
  - *Fix*: Cut right on the punchline/explosion and snap straight back into `0.0s` loop.

## Persist the Learning
Append a dated entry to `series/<active-series>/analytics/learnings.md`:
```markdown
## YYYY-MM-DD — epNNN-<slug>
- **Drop-off:** `0:02` (-31%), `0:14` (-12%)
- **Root Cause:** ...
- **Rule for Next Script:** ...
```
Always read `analytics/learnings.md` before drafting the next episode in that series.
