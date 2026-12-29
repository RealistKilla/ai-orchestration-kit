# Prompts — s01e05-aisle-five-border-checkpoint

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

### `s01` (0.0–15.0s) — HOOK (2 PM Night-Vision Checkpoint)
- **Characters:** `redline`, `brenda`
- **Prompt:** Absurd bright golden-hour 9:16 vertical grocery aisle shot: sunbeams blast through high windows while Captain Redline perches dramatically atop a barricade of orange nacho boxes wearing bulky glowing green night-vision goggles strapped over his mirrored aviators, aiming a blinding flashlight at a basket of green avocados beneath a sign reading 'AISLE 5 LOCK'; foreground left calm Brenda leans tiredly holding a small white paper cup and yellow megaphone. Keep both faces, goggles, sign, and avocados inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (Max's Sanctuary Aisle Virtue Signal)
- **Characters:** `max`, `redline`
- **Prompt:** Bold bright 9:16 vertical grocery produce-aisle two-shot: Manifesto Max heroically cuts yellow caution tape with giant toy scissors beneath a glittery teal banner reading 'NO BORDERS*' while his hovering quad-drone films his billowing scarf; across the red tile line stands Captain Redline smirking hard with arms crossed pointing toward a velvet rope beside Max's shiny doorway labeled 'VIP LOUNGE'. Keep both faces, banner, drone, and velvet rope inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (Instant 12-Second NIMBY Backpedal)
- **Characters:** `max`, `rex`
- **Prompt:** Hilarious 9:16 vertical produce-aisle shot: sweating panicked Manifesto Max aggressively drags a giant green potted ficus tree in front of a shiny door labeled 'VIP LOUNGE' frantically tapping his smartwatch earpiece as three tiny cartoon backpack silhouettes wait baffled on the left edge; foreground right Rex Blitzer laughs wildly into his sparking microphone under a bright red graphic reading 'NIMBY ALERT'. Keep faces, door sign, tree, and alert inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & CLIFFHANGER (Trucks Bail Out)
- **Characters:** `brenda`, `rex`, `redline`
- **Prompt:** Dramatic 9:16 vertical store-interior shot looking down totally empty stripped grocery shelves holding a single dented green pickle jar; outside the bright glass doors red-and-orange cartoon semi-trucks reverse rapidly in smoke puffs; foreground Brenda stares flatly holding an empty paper cup beside Redline dropping his flashlight in shock and Rex yelling under flashing red siren lights reading 'NO TRUCKS'. Keep all faces, pickle jar, and sign inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-8s] Snap in from VHS click and megaphone squeal. Redline leaps slightly atop the nacho barricade pointing his blinding flashlight at the basket of avocados under blazing 2 PM sunshine: "HALT! Those avocados look undocumented — drop the guac!" [8-15s] Deadpan pan straight to Brenda blinking slowly through her half-closed lids: "It’s 2 PM, you’re wearing night-vision goggles, and that’s Mrs. Kowalski’s insulin."
Audio: VHS click, screechy megaphone feedback, tactical radio static beep, Redline barked soldier parody, Brenda deadpan exhausted register.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-8s] Heroic slow-mo hair flip as Max snips the yellow caution tape dramatically beneath the glittery "NO BORDERS*" banner while his quad-drone circles filming: "From kale to oat milk, this is a borderless Sanctuary Aisle!" [8-15s] Snap-zoom onto Redline grinning wickedly thumbing toward Max's velvet rope: "Yeah, until somebody brings a squeaky cart past your velvet rope!"
Audio: Scissors snip, shimmering harp swell cut short by sarcastic rimshot, drone whirr, Max soaring idealistic preach, Redline mocking gruff chuckle.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-8s] Sweating bullet-drops fly off Max's forehead as he frantically slides the giant potted tree over the VIP door lock speaking rapid-fire polite panic: "Love you spiritually, guys — bathroom’s zoned for equity podcasts only. Security!" [8-15s] Whip-pan to Rex bursting into manic laughter holding up a giant stopwatch reading 00:12: "TWELVE SECONDS to fold faster than a cheap lawn chair!"
Audio: Scraping ceramic pot, rapid panicked tapping, stopwatch ding, Rex hysterical roar.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-8s] Loud truck air-brakes and reversing beep-beep fade out outside the glass. Brenda glances deadpan at the lone dented pickle jar on the bare shelf: "Supply trucks blacklisted us. We’re down to expired pickles." [8-12s] Red siren strobes flash across the freezer glass as Rex throws both hands skyward screaming: "MARTIAL LAW IN FROZEN FOODS!" [12-15s] Hard VHS static wipe to flashing card "NEXT: HR APOCALYPSE!" with booming announcer voice.
Audio: Truck backup beeps, air-brake hiss, record scratch, Brenda flat deadpan, screaming siren, Rex peak apocalypse shout, VHS static snap into booming announcer.
```
