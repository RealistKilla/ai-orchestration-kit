---
name: gtasatire-animation-voice
description: >-
  Guides high-energy motion generation (Kling AI, Runway Gen-4/Act-One,
  Google Veo 3), cartoon lip-sync, local Chatterbox / VoiceStudio multi-voice casting, parody
  GTA HUD overlays, and bold safe-zone subtitles for
  series/02-gta-satire-cartoon. Use during animation, voice, and editing.
---

# GTA-TV Satire Animation, Voice & Editing

Turn locked caricature keyframes into loud, snappy vertical cartoon chaos.

## 1. Match the Video Model to the Shot
- **Kling AI (Action Bursts & Elements):** Use `Elements` / character references and **start-and-end frames** for 3–5s slapstick chases, flying props, jetpack launches, and explosions.
- **Runway Gen-4 / Act-One (or Kling Lip-Sync):** Use for dialogue-heavy close-ups where exaggerated screaming mouths and smug eyebrows sell the joke.
- **Google Veo 3 / 3.1:** Ideal for wild wide-angle chaos (strip-mall crashes, news helicopters, giant donut rolls) with synced cartoon/city SFX.

## 2. Chatterbox / VoiceStudio Local Multi-Voice Casting Pipeline
1. Generate each character's lines cleanly in separate `.wav` tracks via `scripts/tts_chatterbox.py` (or VoiceStudio) using the profiles & `exaggeration`/`cfg_weight` values in `VOICE.md`:
   - **Captain Redline** — loud gravelly AM-radio caller (`0.85` / `0.40`)
   - **Manifesto Max** — over-articulated nasal professor switching to megaphone panic (`0.75` / `0.45`)
   - **Brenda (NPC)** — flat monotone drive-thru cashier (`0.20` / `0.60`)
   - **Rex "Breaking" Blitzer** — unhinged 24/7 cable-news anchor (`0.90` / `0.35`)
   - **TV Announcer** — booming 90s Saturday-morning hype voice (`0.70` / `0.45`)
2. Cut dead air tightly between lines (`50–120ms` overlap makes arguments feel frenetic and funny!).
3. Layer cartoon SFX (`VHS click`, `record scratch`, `laser zap`, `siren`, `honk`, `ui ding`) directly onto comedic beats.

## 3. Assembly & Parody HUD Packaging (CapCut / Premiere / DaVinci)
- **Pacing:** Hard cuts every `1.5–3.0s`; smash zoom `10–20%` on yelling punchlines.
- **GTA-TV Visual Gags (Safe Zone Only — `top 14%–bottom 78%`, `left 6%–right 85%`):**
  - Fake parody mini-map blinking chaotically
  - Outrage Meter / angry-emoji Wanted Stars
  - Breaking-news lower-third ticker with absurd headlines
  - Split-second VHS static transition between cold-open and loop bumper
- **Captions:** Bold **yellow-outlined or white-with-black-stroke** pop-up word captions, high contrast, positioned cleanly above the bottom UI danger zone.
- **Color Grade:** Push saturation + golden-hour sunset contrast slightly, add subtle chromatic aberration on impacts.
