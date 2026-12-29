# Prompts — s01e09-the-great-hoa-recount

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
- *(Optional cameo note: Uses only the 4 core cast anchors (`redline`, `max`, `brenda`, `rex`) — ready immediately after image quota reset.)*

---

## Keyframe Prompts (Starting Frames for `workflows/episode_keyframe_loop.py`)

### `s01` (0.0–15.0s) — HOOK (Laundromat Voting Obstacle Course)
- **Characters:** `redline`, `max`
- **Prompt:** Absurd 9:16 vertical interior shot of a bright retro neon laundromat full of spinning dryers: left side Captain Redline blocks a cardboard ballot box flexing beside a metal pull-up bar and sign reading 'VOTE RULES?!'; right side Manifesto Max holds up a glowing tablet gesturing enthusiastically toward a glossy silver Wi-Fi smart-fridge displaying tiny cartoon dancing icons. Keep both faces, dryers, bar, and fridge inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (9% vs. 82% Shock Upset)
- **Characters:** `rex`, `redline`, `max`
- **Prompt:** Shock-comedy 9:16 vertical laundromat shot: center-top glows a huge crisp election bar chart reading '9% VS 82%' with two tiny red and green bars crushed beside a gigantic gold bar; foreground Rex Blitzer yells jubilantly waving his sparking microphone while Captain Redline and Manifesto Max drop their clipboards mouths gaping wide in pure comic horror. Keep all three faces and chart inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (Bipartisan Cement-Mixer Collusion)
- **Characters:** `redline`, `max`
- **Prompt:** Darkly hilarious 9:16 vertical golden-hour curb shot outside the laundromat: Captain Redline and Manifesto Max stand side-by-side flashing identical manic cartoon grins holding a brown cardboard box labeled 'BALLOTS' directly over the rotating mouth of a bright orange cement mixer truck; a crisp golden ribbon graphic reads 'BIPARTISAN!'. Keep both faces, box, and mixer drum inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & CLIFFHANGER (Brenda Wins)
- **Characters:** `rex`, `brenda`
- **Prompt:** Iconic 9:16 vertical golden-hour finale-setup shot: Rex Blitzer leaps excitedly pulling a black tarp off a glowing neon scoreboard reading 'BRENDA 82%' beneath a crisp red digital clock showing '00:05:00'; sitting completely calm atop the orange cement-mixer fender on the right, deadpan Brenda sips from her white paper coffee cup wearing her crooked visor. Keep both faces, scoreboard, and clock inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-7s] Snap in from VHS click and spinning washing-machine rumble. Redline pounds his chest guarding the pull-up bar barking: "Two IDs, truck title, and thirty push-ups to vote!" [7-15s] Whip-pan to Max doing an awkward wiggle beside the glowing smart-fridge waving his tablet smugly: "Simply submit a fourteen-day ranked-choice smart-fridge interpretive dance!"
Audio: VHS click, tumbling dryer thump, metal bar clank, smart-fridge chime, Redline strict boot-camp bark, Max dizzying bureaucratic cheer.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-8s] Huge glowing bar chart shoots upward with triumphant brass fanfare as Rex points wildly howling: "Both clowns buried at nine percent — mystery write-in leads at EIGHTY-TWO!" [8-15s] Rapid smash-zoom double scream — Redline turns purple yelling "RIGGED!" and Max flings his scarf upward screaming "Russian disinformation against my vibes!"
Audio: Breaking brass fanfare, rising cartoon slide-whistle, clattering clipboards, Rex hysterical triumph, synchronized frantic denial yells.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-8s] Cement mixer rumbles loud outside while Redline and Max beam warmly arm-in-arm tilting the cardboard ballot box over the chute; Max speaks solemnly: "Voters didn’t get us — lock the box in concrete for their safety!" [8-15s] Redline pats Max's shoulder wiping a proud tear grinning wickedly: "Amen! Nothing saves democracy like ditching ballots when we lose!"
Audio: Loud churning cement mixer, warm cheesy patriotic violin swell played straight over pure corruption, calm sincere bipartisan harmony.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-8s] Record scratch as Rex whips the black tarp flying revealing "BRENDA 82%" glowing huge! Brenda takes one tiny sip sitting atop the cement mixer: "I didn’t run. They wrote ‘tired lady with receipt.’ Vault opens in five." [8-12s] Red clock ticks loud to 00:05:00 as Rex screams straight into the lens: "MIDNIGHT SHOWDOWN!" [12-15s] Hard VHS static wipe to golden card "NEXT: FINALE!" with booming announcer voice.
Audio: Record scratch, flying tarp snap, loud countdown tick-tock, Brenda bone-dry deadpan, Rex screaming crescendo, VHS static snap into deep 90s announcer.
```
