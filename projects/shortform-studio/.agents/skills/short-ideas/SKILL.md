---
name: short-ideas
description: >-
  Generates 10 to 20 ranked YouTube Shorts and Instagram Reels episode ideas
  tailored to a specific series using curiosity hooks, trend angles, comment
  mining, and high-share ("sends per reach") triggers. Use when the user asks
  for new episode ideas, brainstorming, or content backlog topics.
---

# Short-Form Ideas Generator

Generate scroll-stopping, shareable vertical video concepts tailored to the active series.

## Prerequisites
Read the active series' `SERIES_BIBLE.md`, `VOICE.md`, and (if present) `analytics/learnings.md` and `analytics/stats-log.csv` so ideas double down on what already works.

## Workflow
1. **Mine Inputs**: Check recent top-performing rows in `stats-log.csv`, viewer comments requesting Part 2s, or current trends matching the series' lane.
2. **Generate 10–20 Concepts** mixing 4 proven buckets:
   - **Crossover / "What If" Spectacle**: Instant premise people understand in 1 second.
   - **Escalating Conflict**: Tiny mundane trigger → absurd peak chaos.
   - **Nostalgia / Recognition Trap**: Familiar trope or UI gag viewers immediately recognize and send to friends.
   - **Debate / Comment Bait**: Benign absurd choice or hot take that invites replies without violating platform rules.
3. **Rank Every Idea** in a table:
   `| Rank | Working Title | Hook Angle (0–3s) | Target Length | Share Trigger (Why someone sends it) | Effort (Low/Med/High) |`
4. **Pick the Top 3** and offer to scaffold them with `python scripts/new_episode.py <series> <episode-slug>`.

## Quality Rules
- Every idea must be visually understandable **with the sound muted**.
- Cut ideas that require more than 3 seconds of backstory to make sense.
- Never propose hate speech, slurs, doxxing, or real-world violence incitement.
