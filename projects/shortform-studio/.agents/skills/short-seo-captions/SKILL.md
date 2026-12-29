---
name: short-seo-captions
description: >-
  Creates dual-platform upload packages for YouTube Shorts (SEO title,
  searchable description, 3 to 5 hashtags, pinned comment) and Instagram Reels
  (hook inside the first 125-character fold, share CTA, 3 to 5 targeted
  hashtags, watermark-free cross-post checklist). Use when filling out
  publish.md before uploading an episode.
---

# Shorts & Reels SEO + Captions Packager

Write platform-native upload copy into the episode's `publish.md` without spamming hashtags or leaking watermarks across platforms.

## YouTube Shorts Package
1. **Title** (`<= 60 chars`): Top pick from `short-title` (keywords natural, no hashtag dump in title).
2. **Description** (2–4 crisp lines):
   - Line 1: Natural-language summary containing 1–2 searchable terms (e.g., *PS1 low-poly action*, *retro 32-bit*, *animated satire*).
   - Line 2: Soft CTA (series follow / watch Part 1).
   - Line 3: Credits/disclosure note if needed (note: check YouTube's **altered/synthetic content** disclosure toggle accurately in Studio).
3. **Hashtags**: **3–5 targeted tags** max (e.g., `#shorts #ps1graphics #lowpoly #retro3d`).
4. **Pinned Comment**: Open question or playful in-universe prompt to trigger replies.

## Instagram Reels Package
1. **First 125 Characters (The Fold)**: Instagram truncates captions after ~125 chars with `...more`. Put the **entire hook/punchline inside the first 125 characters**.
2. **Body** (1–2 short lines): Light context + **"send to a friend who..."** share CTA (Instagram heavily weights *sends per reach*).
3. **Hashtags**: **3–5 hyper-relevant niche tags** (do NOT paste 30 generic tags).
4. **Cover Frame Note**: Confirm 4:5 center-crop safe text from `short-thumbnail`.

## Cross-Post Checklist
- Export **clean watermark-free master** (`1080×1920`, H.264/AAC) — never download from TikTok/IG with logos and re-upload to YouTube.
- Verify no copyrighted commercial audio clips risk muting/demonetization.
- Run `python scripts/lint_short.py <episode-dir>` to verify title length, 125-char IG fold, and hashtag counts.
- **Human-in-the-loop gate**: Wait for user review before uploading.
