# Shortform Studio — Root Rules

These rules apply to every series and episode in `shortform-studio`.

## 1. Vertical Format & Safe Zones (9:16 — 1080×1920)
- Every storyboard, keyframe prompt, HUD overlay, and caption must target **9:16 vertical (`1080x1920`)**.
- Keep critical subjects, faces, action, and text inside the **universal safe zone**:
  - **Top margin:** keep clear `0%–14%` (top `270px` — platform search/header/audio pills).
  - **Bottom margin:** keep clear `78%–100%` (bottom `420px` — captions, channel handle, descriptions, scrub bar).
  - **Left margin:** keep clear `0%–6%` (`65px`).
  - **Right margin:** keep clear `85%–100%` (right `160px` — like, comment, share, remix icons).
- For Instagram Reels grid thumbnails, keep the main visual and 2–4 word text hook inside the **center 4:5 crop** (`1080x1350`).

## 2. Human-in-the-Loop Gate
- **Never** auto-publish videos, upload drafts, reply to comments, or pin comments on YouTube Studio or Instagram without explicit user approval.
- Output ready-to-review packages (`publish.md`, drafted replies, diagnostics) and wait for a clear "go".

## 3. Anti-"AI Slop" Quality Gate
- Every script must be passed through `short-humanizer` and checked with `python scripts/lint_short.py <episode-dir>` before asset generation.
- Avoid cliché filler intros (*"In a world where..."*, *"Buckle up"*, *"Let's dive in"*, *"In today's video"*). Open directly in motion or conflict inside **0–3 seconds**.
- Do not repeat thumbnail/cover text verbatim in the YouTube Shorts title.

## 4. Combining Root Skills + Series Skills
Always pair the shared studio skills (`short-*`) with the active series' specialized skills:
1. Read the active series' `AGENTS.md`, `SERIES_BIBLE.md`, and `VOICE.md` first.
2. Use root skills (`short-ideas`, `short-plan`, `short-hook`, `short-script`, `short-humanizer`, `short-title`, `short-thumbnail`, `short-seo-captions`, `short-repurpose`, `short-retention`, `short-stats`, `short-reply`, `new-series`) for platform growth, scripting, packaging, and analytics.
3. Use the active series' skills (`retro32-*`, `gtasatire-*`, or future series skills) for visual style, prompts, motion, audio, and series-specific writing rules.
4. Before writing a new script, check the active series' `analytics/learnings.md` (if present) so retention fixes carry forward.

## 5. Episode Folder Conventions
- Scaffold new episodes with `python scripts/new_episode.py <series> <episode-slug>`.
- Scaffold new series with `python scripts/new_series.py <slug> "<Title>"`.
- Track media binaries locally in `assets/` (gitignored) and keep all scripts, prompts, shot lists, notes, and analytics CSVs in Git.
