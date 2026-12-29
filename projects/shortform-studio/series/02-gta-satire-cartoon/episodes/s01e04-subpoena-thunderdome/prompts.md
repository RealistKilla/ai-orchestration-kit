# Prompts — s01e04-subpoena-thunderdome

- **Format:** 9:16 vertical (`1080×1920` final · `720p` Gemini Omni 1.2 Flash production / `360p` draft)
- **Clip Plan:** **4 × 15-second** clips (`s01`–`s04`) stitched via `scripts/assemble_episode.py`
- **Master Style Suffix:**
  > Bold adult-animation 2D cel-shaded cartoon, thick black ink outlines, exaggerated caricature proportions, oversaturated golden-hour coastal Sunburn County sunset palette, expressive GTA-TV parody aesthetic, clean flat shading
- **Negative Guardrails (folded into natural language for Omni):**
  > photorealistic, real human face, photograph, live action, real politician likeness, muddy muted colors, soft watercolor, anime pastel, blurry low-contrast, 3D uncanny valley, text gibberish

---

## Cast Reference Anchors (Series 2)
- `redline`: `series/02-gta-satire-cartoon/assets/characters/01-captain-redline.jpg`
- `max`: `series/02-gta-satire-cartoon/assets/characters/02-manifesto-max.jpg`
- `brenda`: `series/02-gta-satire-cartoon/assets/characters/03-brenda-npc.jpg`
- `rex`: `series/02-gta-satire-cartoon/assets/characters/04-rex-blitzer-anchor.jpg`
- *(Optional cameo note: Add `gigabrain` (`assets/characters/05-baron-gigabrain.jpg`) once image quota resets for the drone ownership banner cameo in `s04`.)*

---

## Keyframe Prompts (Starting Frames for `workflows/episode_keyframe_loop.py`)

### `s01` (0.0–15.0s) — HOOK (Food-Court Thunderdome Opening)
- **Characters:** `max`, `redline`, `rex`
- **Prompt:** Chaotic 9:16 vertical cartoon shot inside a glowing retro strip-mall food court: dramatic yellow overhead spotlights shine on a banner reading 'HEARING #48'; Manifesto Max sits stacked on three booster chairs slamming a huge plastic wooden gavel, facing Captain Redline revving his chrome leaf blower behind a witness microphone labeled 'REDLINE COIN'; foreground left Rex Blitzer shouts into a sparking TV mic grinning maniacally. Keep all three faces, banner, and gavel inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (Viral Clip Farming vs. Meme Boards)
- **Characters:** `max`, `redline`
- **Prompt:** Frantic 9:16 vertical two-shot at the food-court hearing table: Manifesto Max poses dramatically facing a glowing ring-light smartphone on a tripod wiping a fake crocodile tear; Captain Redline stands smirking wide-jawed holding up a huge white foam poster board displaying a simple cartoon crying green avocado, wearing a shiny sticker labeled 'BUY THE DIP'. Keep both faces, ring-light, and poster inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (Reclaiming My Time Buzzer Brawl)
- **Characters:** `redline`, `max`, `rex`
- **Prompt:** Explosive 9:16 vertical food-court wide shot: Captain Redline and Manifesto Max lean violently over the table slamming giant glowing red buzzers as comic yellow sparks fly into a cheese nacho tray between them; right above them in upper-center sits a glowing red scoreboard reading 'BILLS: ZERO' while Rex Blitzer laughs wildly throwing paper dollar signs upward in the foreground. Keep all three faces, buzzers, and scoreboard inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & CLIFFHANGER (Everything Sold)
- **Characters:** `brenda`, `redline`, `max`
- **Prompt:** Dramatic 9:16 vertical food-court shot looking up at tall glass skylights: hovering dark quad-drones unfurl a bright red banner outside reading 'SOLD OUT'; in the foreground calm Brenda holds up a blue paper eviction notice marked '2X RENT' while behind her Redline punches his fist down furiously beside baffled Manifesto Max. Keep all three faces, banner, and notice inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-8s] Snap in from VHS click and wrestling bell ding. Max slams the comically oversized gavel sending ketchup packets flying across the table: "Order! Answer for the tariff wall and your shady Hot-Sauce Crypto Coin!" [8-15s] Whip-pan to Rex waving his sparking mic excitedly while a red flashing donate bar scrolls beside him: "Zero bills being passed, folks, but the fundraising links below are HOT!"
Audio: VHS click, boxing-ring bell, hollow plastic gavel whack, buzzing leaf blower idle, Max pompous echoing bark, Rex booming carnival hype.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-7s] Max whips dramatically toward the glowing ring-light phone reading off his palm with fake trembling lip: "Why do you hate puppies? Hold on — let my editor add sad piano!" [7-15s] Smash-zoom onto Redline slapping the goofy crying-avocado poster board straight toward camera flashing his huge square-jaw grin: "Executive Leaf-Blower Privilege! Buy Redline Coin before it rugs!"
Audio: Cheesy two-second sad piano chord cut abruptly by horn honk, cardboard slap, Max overacted whisper-sobbing, Redline shameless infomercial bark.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-8s] Rapid ping-pong cuts as Redline slams his buzzer yelling "I reclaim MY time!" and Max slams right back spraying sweat "Witnesses can’t reclaim time — I reclaim it!" sparks flying across the nacho tray. [8-15s] Pull out to Rex Blitzer tossing cartoon confetti dollars beside the blazing "BILLS: ZERO" board roaring: "Zero answers, forty grand raised in fake outrage dollars!"
Audio: Rapid game-show buzzer mashing, electric crackle, cheering crowd track, overlapping shouting, Rex hysterical sports-caster peak.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-8s] Record scratch into quiet hum of distant drones. Brenda raises the blue "2X RENT" slip staring completely flat at the camera: "While you clipped TikToks, GigaBrain bought the highway and my apartment. Rent doubled." [8-12s] Redline snaps upright slamming his fist into his glove with manic grit: "Lock the aisles!" [12-15s] Hard VHS static wipe to flashing title card "NEXT: AISLE-FIVE BORDER CHECKPOINT!" with booming announcer voice.
Audio: Record scratch, quiet drone buzz, Brenda bone-dry monotone, heavy glove slam, VHS static snap into booming 90s announcer.
```
