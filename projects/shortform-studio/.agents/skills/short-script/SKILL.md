---
name: short-script
description: >-
  Writes retention-engineered vertical scripts for YouTube Shorts and
  Instagram Reels using the Verbose Scene-First Screenplay Format (spatial
  blocking, prop & hand locks, full scene prose with slotted dialogue blocks,
  and off-screen-safe audio direction). Use when drafting or revising an
  episode script.
---

# Short-Form Scriptwriter (Verbose Scene-First Screenplay Standard)

Write clear, visually grounded vertical scripts — never cramped 1-line table cells. A single scene can take half a page or more when it makes the physical staging, motivation, prop continuity, and dialogue unmistakable for both human readers and AI video models.

## Prerequisites
1. Read the active series' `AGENTS.md`, `SERIES_BIBLE.md`, `VOICE.md`, and `analytics/learnings.md` (if present).
2. Read the episode's `brief.md`.
3. Activate the series' own writing/style skill alongside this one (e.g., `gtasatire-episode-writer` for Series 2).

## Mandatory Format: Verbose Scene-First Screenplay

### 1. Episode Header & Spatial Map
Start `script.md` with:
- Title, Target Duration, Format (e.g., `8 × 6–10s` One-Shot Sitcom Formula), Continuity Handoff from the prior episode, and Safety Checkboxes.
- **Episode Setting & Spatial Map:** Describe the room/location, lighting/palette, and exact positions of every character, counter, prop, doorway, and background wall relative to one another so eyelines match across every cut.

### 2. Full Scene Blocks (`### Scene N (start–end — Ns) | Setup X`)
Write every scene in rich, unhurried screenplay prose containing all five blocks:
1. **Camera & Framing:** Locked camera angle, lens/framing distance, 9:16 safe-zone notes, what **IS** visible, and what is strictly **NOT** visible.
2. **Prop & Hand Lock:** Explicit `Right hand`, `Left hand`, and `Do not spawn` list. **Never ask an already-occupied hand to reach for another prop** (otherwise video models sprout a 3rd arm!).
3. **Scene Action & Slotted Dialogue:**
   - First describe the room, posture, facial state, and opening physical beat **before** the character speaks.
   - Slot the exact spoken line inline right where it occurs using a blockquote:
     ```markdown
     > **CHARACTER:** "Exact spoken line goes here."
     ```
     *(Use natural lowercase `my` / `me` — never ALL-CAPS 2-letter words that TTS/Omni spell out letter-by-letter.)*
   - Immediately after the blockquote, describe the follow-through reaction, eye shift, hold beat, and why we cut to the next scene.
4. **Audio & SFX (Off-Screen Safe):** Separate in-frame sound from post-production sound. **Never name unseen physical objects (e.g., `"keyboard"`, `"helicopter"`, `"chopper"`, `"strobe"`) inside visual I2V motion prompts**, because video models materialize named objects directly into the frame!
5. **Pacing Check:** Spoken word count strictly **`<= 2.1 words/sec`** per clip (leaving `>= 1.2s` silent/reaction cushion at the end so speech never clips off).

### 3. Production Index (Optional Quick Table)
Keep a compact summary index at the bottom mapping `Scene → Setup → Duration → Words/sec → Cut Motivation`.

## Core Story & Retention Rules
- **0–3s Hook:** Open directly inside conflict, absurdity, or clear stakes on frame 1 (no greetings, no filler intros).
- **Cause & Effect ("Therefore / But"):** Every scene must directly answer, trigger, or escalate the scene before it — zero disconnected one-liners or unmotivated leaps.
- **No Crowded Frames:** Max 1 hero text prop per camera setup; keep backgrounds clean and consistent.
- **Seamless Ending / Cliffhanger:** End on a crisp reaction, reveal, or loop cue.

## Mandatory Post-Write Steps
1. Run the `short-humanizer` skill on all spoken dialogue and on-screen text.
2. Run the automated linter:
   ```powershell
   python scripts/lint_short.py <path-to-episode-dir>
   ```
   *(The linter extracts only quoted `> **CHARACTER:** "..."` spoken lines when calculating duration so rich scene prose never triggers false duration warnings.)*
3. Fix any warnings before generating keyframes or video clips.
