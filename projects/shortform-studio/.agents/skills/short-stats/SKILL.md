---
name: short-stats
description: >-
  Logs and compares YouTube Shorts and Instagram Reels KPIs in each series
  analytics/stats-log.csv (views, average percentage viewed, stayed-to-watch,
  shares, saves, comments) to identify winning hooks and formats. Use when
  recording new metrics or reviewing channel/series performance.
---

# Short-Form Stats Tracker

Track the metrics that actually predict algorithmic distribution — not vanity counts alone.

## Priority Metrics
- **YouTube Shorts**:
  1. `stayed_to_watch_pct` (target: `>= 70%`)
  2. `avg_pct_viewed` (target: `>= 90%` on 25–45s; `>= 105%` via loop on 15–25s)
  3. `views`, `comments`, `shares`
- **Instagram Reels**:
  1. `shares` (sends per reach — strongest growth signal)
  2. `avg_pct_viewed` / watch time
  3. `saves`, `comments`, `views`

## CSV File Location
Each series tracks its own log at:
`series/<series-folder>/analytics/stats-log.csv`

Schema:
`episode,date,platform,views,avg_pct_viewed,stayed_to_watch_pct,shares,saves,comments,hook_type,notes`

## Workflow
1. Add or update rows using the user's reported numbers (never invent metrics).
2. Compare episodes grouped by `hook_type`, length, and platform.
3. Highlight:
   - **Double Down**: Top 20% performers and what pattern they share.
   - **Cut / Fix**: Bottom 20% performers and which step (`short-hook`, `short-script`, `short-title`) to adjust.
4. Save key takeaways to `series/<series-folder>/analytics/learnings.md`.
