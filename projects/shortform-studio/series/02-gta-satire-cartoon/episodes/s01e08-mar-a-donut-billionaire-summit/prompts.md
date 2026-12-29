# Prompts — s01e08-mar-a-donut-billionaire-summit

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
- *(Optional cameo note: Add `gigabrain` (`assets/characters/05-baron-gigabrain.jpg`) once image quota resets to replace the generic silhouetted oligarch in `s03`.)*

---

## Keyframe Prompts (Starting Frames for `workflows/episode_keyframe_loop.py`)

### `s01` (0.0–15.0s) — HOOK ($500k Glazed Cruller Summit)
- **Characters:** `redline`, `rex`
- **Prompt:** Gaudy hyper-saturated 9:16 vertical ballroom inside a giant pink frosted gold-plated donut: chandeliers sparkle above a plush table displaying golden-wrapped crullers labeled '$500K/SEAT'; Captain Redline raises a champagne glass grinning smugly beside two shadowy tuxedoed oligarchs; foreground left Rex Blitzer gestures excitedly beside a tall glittering golden shrimp fountain shaped like an eagle. Keep faces, table sign, and eagle fountain inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (Waiter Max Caught Pitching Donors)
- **Characters:** `redline`, `max`
- **Prompt:** Hilarious 9:16 vertical banquet two-shot inside the golden donut ballroom: Captain Redline rips a white napkin off a tall lanky waiter exposing Manifesto Max wearing a crooked black clip-on bow tie and round glasses, awkwardly balancing a tray of green oat-milk martinis while hiding glossy blue brochures reading 'GREEN PAC' behind his tray; a crisp red badge reads 'CAUGHT LIVE'. Keep both faces, bow tie, tray, and sign inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (Cocktail-Napkin Town Carve-Up)
- **Characters:** `redline`, `max`
- **Prompt:** Sharp satirical 9:16 vertical depth-contrast shot in the golden ballroom: crisp foreground shows two calm identical tuxedoed cartoon billionaire silhouettes clinking crystal glasses over a pink paper cocktail napkin scribbled with a pie chart reading 'WATER' and 'POWER'; right behind them in chaos, Captain Redline and Manifesto Max tackle each other straight through a collapsing golden shrimp fountain splattering sauce. Keep napkin text, silhouettes, and rivals inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & CLIFFHANGER (Hot Mic Live)
- **Characters:** `brenda`, `rex`
- **Prompt:** Crisp 9:16 vertical twilight shot at the Mega-Mart drive-thru booth: calm deadpan Brenda leans back with tired half-closed eyelids pressing a glowing red microphone button labeled 'HOT MIC LIVE' pinned down with two yellow mustard packets; visible outside the glass behind her, glowing car headlights honk furiously across the dark lot as Rex Blitzer leans out his news chopper grinning wild. Keep Brenda, red button, and Rex inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-8s] Snap in from VHS click and gaudy champagne pop. Inside the glittering gold-plated donut ballroom, Redline beams clinking flutes proudly beside the $500K/SEAT pastries: "Half a million per glazed cruller keeps the peasants off Hole 9!" [8-15s] Whip-pan to Rex grinning maniacally gesturing toward the towering golden shrimp eagle: "Forget Congress — tax rates get decided beside the shrimp eagle!"
Audio: VHS click, champagne cork pop, fancy string-quartet flourish drowned out by loud clinking, Redline pompous boast, Rex breathless insider shout.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-8s] Dramatic towel-whip rip exposing Max's crooked clip-on bow tie and stuffed brochures. Redline points fiercely right into Max's sweating nose: "You called me corrupt, then begged the SAME billionaires in a bow tie?!" [8-15s] Max freezes awkward-smiling juggling the rattling green martini glasses: "It’s strategic philanthropy — same loophole, nicer tweets!"
Audio: Sharp linen whip, rattling cocktail glasses, guilty squeak, Redline booming triumphant rage, Max shameless fast-talking spin.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-8s] Redline and Max crash dramatically into the collapsing shrimp tower behind them yelling muffled insults while two calm tuxedoed billionaires quietly draw lines across the pink "WATER / POWER" napkin smiling effortlessly: "Let ’em yell about bathrooms while we buy the water pipes!" [8-15s] Both billionaires clink crystal glasses laughing smoothly: "Give red a trophy, green a tote bag — works every cycle!"
Audio: Shrimp-tower crash, muffled cartoon wrestling grunt, smooth jazz clink, silky condescending yacht-club laughter.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-8s] Record scratch into quiet radio hiss. Brenda calmly taps the mustard-pinned glowing "HOT MIC LIVE" intercom button speaking bone-dry: "You leaned on the intercom. Whole town heard you sell their water." [8-12s] Furious wave of car horns erupts outside as Rex hangs out his diving chopper roaring: "Snap recall vote RIGHT NOW!" [12-15s] Hard VHS static wipe to flashing card "NEXT: HOA RECOUNT!" with booming announcer voice.
Audio: Record scratch, radio static beep, Brenda deadpan sting, chorus of angry car horns, chopper dive, Rex manic hype, VHS static snap into booming announcer.
```
