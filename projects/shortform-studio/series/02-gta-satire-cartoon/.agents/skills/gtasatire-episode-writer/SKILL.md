---
name: gtasatire-episode-writer
description: >-
  Writes cause-and-effect equal-opportunity GTA-TV cartoon satire scripts
  using the Verbose Scene-First Screenplay Format, One-Shot Sitcom locked
  camera setups (8 x 6-10s = 60-62s), prop & hand locks, deadpan NPC
  punchlines, and YouTube/Instagram monetization safety checks. Use when
  writing episodes for series/02-gta-satire-cartoon.
---

# GTA-TV Satire Episode Writer

Write razor-sharp, cause-and-effect adult-cartoon satire scripts where rival partisan caricatures escalate mundane everyday frustrations into absurd bureaucratic or political circus — grounded in vivid, verbose screenplay staging rather than cramped buzzword soup.

## Format: Verbose Scene-First Screenplay + One-Shot Sitcom Formula
- **Pair with `short-script`:** Write full multi-paragraph scenes (`### Scene N (start–end — Ns) | Setup X`) with **Episode Setting & Spatial Map**, **Camera & Framing**, **Prop & Hand Lock**, **Scene Action & Slotted Dialogue** (`> **CHARACTER:** "..."`), **Off-Screen-Safe Audio**, and **Pacing Check** (`<= 2.1 words/sec`).
- **One-Shot Sitcom Structure (`8 × 6–10s = 60–62s`):**
  - 1 locked camera setup per scene (shot / reverse-shot sitcom cuts; reuse 4–5 clean setups per episode).
  - Zero `last_frame` chaining drift (`chain_from_prev: false`, `use_master_refs: false`).
  - Max 1 readable hero text prop per camera setup.
- **Cause-and-Effect Storytelling ("Therefore / But"):**
  - Every gag and line must grow logically out of the exact previous scene (never drop random disconnected jokes or jargon viewers can't parse).
  - Set up the mundane trigger → have one side try to cheat it → have the other side block it with hypocritical red tape → reveal the corporate/insider loophole → end with Brenda's deadpan reality check or cliffhanger.
- **Dialogue Hygiene:**
  - Use natural lowercase `my` / `me` (never ALL-CAPS 2-letter words — Omni spells them `"em-why"` / `"em-ee"`).
  - Target `<= 2.1 words/sec` per clip so every punchline lands cleanly with `>= 1.2s` hold/reaction cushion.
  - **Never name unseen physical objects in visual prompts** (e.g., `"keyboard"`, `"helicopter"`, `"chopper"`, `"strobe"`, `"siren"`). Keep unseen SFX abstract or layered in post.

## Equal-Opportunity & Monetization Pre-Flight Checklist
Every script MUST pass before saving:
- [ ] **Balanced Ridicule:** Both rival archetypes look equally self-important, hypocritical, and absurd.
- [ ] **Logic Check:** Every line makes plain everyday sense and connects cleanly to the previous scene.
- [ ] **Fictional Archetypes Only:** No real private citizens, no defamatory claims, no election misinformation.
- [ ] **Zero Slurs / Hate Speech:** Mock *performative political behavior and hypocrisy*, never protected identities.
- [ ] **Cartoon Slapstick Only:** Confetti, goofy props, deadpan reactions — no graphic gore or real-world violence incitement.
- [ ] **Zero Preaching:** No "and the lesson is..." ending; end on a dry joke or cliffhanger.

## Post-Write Steps
1. Pair with `short-humanizer` to ensure dialogue sounds spoken, witty, and human.
2. Run `python scripts/lint_short.py <episode-dir>` and verify `Result: CLEAN`.
