---
name: gtasatire-character-style
description: >-
  Creates consistent bold 2D cel-shaded adult-cartoon caricature sheets,
  expression packs, and Sunburn County World Bible prompts for Midjourney
  (--cref/--sref), Flux/ComfyUI, and GPT-Image. Use when designing characters
  or keyframes for series/02-gta-satire-cartoon.
---

# GTA-TV Satire Character & Style Consistency

AI cartoon animation collapses fast if characters morph between cuts. Lock character sheets and the world style **before** generating video clips.

## 1. Master World Bible Suffix
Append this style block to every keyframe prompt so backgrounds and characters share one show look:
> bold adult animated satire cartoon, GTA in-game TV show parody style, thick black ink outlines, vibrant cel-shaded colors, exaggerated caricature anatomy, sun-drenched coastal strip-mall city, golden-hour orange and cyan lighting, crisp vector-like shading, vertical composition --ar 9:16

## 2. Character Sheet Workflow
Generate a **neutral-background turnaround sheet** for each recurring caricature first:
- Front view, side view, 3/4 view
- 3 core expressions: `smug grin`, `veins-popping screaming`, `stunned panic` (or `deadpan half-lid stare` for NPCs)
- Distinct color silhouette (so viewers recognize each rival in **0.3 seconds** even muted on a small phone!)

## 3. Consistency Locking Across Tools
- **Midjourney v6 / v7:** Save your best turnaround sheet URL and reuse `--cref <character-url> --cw 80` plus `--sref <world-frame-url>` on every shot.
- **Flux / ComfyUI:** Use **IP-Adapter Face/Style** or character reference nodes paired with **Canny/Depth ControlNet** for extreme action poses (jumping off golf carts, smashing through donut signs).
- **GPT-Image / Image-Edit Models:** Upload the saved character sheet directly and ask for the next beat's camera angle while keeping outfit, colors, and proportions locked.

## 4. Negative Prompt Guardrails
Exclude: `photorealistic, real human face, real politician likeness, live action, muddy muted colors, soft watercolor, anime pastel, blurry low-contrast, 3D uncanny valley, gibberish text`.

Save all sheet references and shot prompts into `character-sheets.md` and `prompts.md`.
