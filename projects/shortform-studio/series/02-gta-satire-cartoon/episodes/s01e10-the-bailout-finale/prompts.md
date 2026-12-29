# Prompts — s01e10-the-bailout-finale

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
- *(Optional cameo note: Add `gigabrain` (`assets/characters/05-baron-gigabrain.jpg`) once image quota resets if you want Baron Sterling hovering with his drone swarm in `s01`.)*

---

## Keyframe Prompts (Starting Frames for `workflows/episode_keyframe_loop.py`)

### `s01` (0.0–15.0s) — HOOK (Midnight 5-Star Vault Brawl)
- **Characters:** `redline`, `max`, `rex`
- **Prompt:** Explosive 9:16 vertical midnight neon GTA-TV finale shot at a gold-trimmed golf green: behind looms a colossal gleaming steel bank vault marked '$30M' beneath a glowing red countdown '23:59:50'; left, Captain Redline drifts a jet-rocket-strapped neon-orange golf cart shooting red hot-sauce flames; right, Manifesto Max pilots a goofy tall green-cardboard triple-matcha exo-suit shooting frothy matcha beams; upper sky, Rex Blitzer leans out of his blazing Channel 04 chopper waving a sparking mic. Keep all three faces, vault, and countdown inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (Brenda Scans the Receipt)
- **Characters:** `brenda`, `redline`, `max`
- **Prompt:** Iconic slow-motion-style 9:16 vertical shot directly in front of the glowing steel '$30M' vault door: calm deadpan Brenda stands center holding up her crumpled white coffee receipt against a bright green digital keypad reading 'ACCESS: OK'; frozen mid-air left and right are colliding red hot-sauce flames and green matcha beams, while Redline and Max drop their jaw-dropped weapons beaming nervously sucking up to her. Keep all three faces, receipt, and keypad inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (Lights On & Aruba Severance)
- **Characters:** `brenda`, `rex`
- **Prompt:** Triumphant comedic 9:16 vertical sunrise shot over Sunburn County: every background streetlight blazes bright warm gold behind a gleaming empty open steel bank vault containing a single tiny crumpled pile labeled '$4.50'; foreground calm Brenda wears cheap black sunglasses lifting a crisp white boarding pass reading 'ARUBA' with the faintest satisfied half-smirk; upper right Rex Blitzer laughs wildly throwing confetti out of his chopper. Keep faces, ticket, and $4.50 label inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & SEASON 2 HOOK (2028 Starts Now)
- **Characters:** `redline`, `max`, `rex`
- **Prompt:** Iconic Season-2-hook 9:16 vertical golden-hour shot: a tiny jetliner streaks across the vivid orange-pink sunset sky above the open vault; Captain Redline slams a glowing red sticker reading '2028' onto his forehead while Manifesto Max pops open a tiny cardboard podium grappling directly with him over one crumpled '$4.50' cash bill; sharp foreground Rex Blitzer leans straight into the camera winking with giant manic toothy grin. Keep all three faces, '2028' sticker, and bill inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-7s] Snap in from VHS click and rocket roar. Flames and green froth beams explode beside the gleaming "$30M" vault door as Rex screams from his low-hovering chopper: "Five wanted stars, ten seconds to midnight! Jet-cart vs. matcha-mech!" [7-15s] Rapid ping-pong cuts: Redline revs his rocket golf cart roaring "That bailout’s MINE!" and Max stomps the wobbling matcha-mech shouting back "Back off, Grandpa Tariff!"
Audio: VHS click, twin rocket afterburner, stomping cardboard mech boom, laser fizz, chopper rotor, Rex 5-star overdrive, booming rival shouts.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-8s] Crisp record scratch pausing explosions mid-air as Brenda strolls straight through the frozen beams, dabs mustard off the barcode, and taps the glowing green scanner (*BEEP*): "Excuse me. Still on shift — scanning this dumb receipt." [8-15s] Heavy steel vault gears unlock bursting warm golden light as Redline and Max suddenly drop weapons beaming desperately: Redline "Wait, Brenda, remember I respected your lunch breaks?!" Max "I wrote a poem about your apron!"
Audio: Record scratch, calm footsteps, crisp barcode beep, heavy pneumatic steel vault unlock, sparkling gold harp swell, Brenda bone-dry monotone, panicked suck-up pleading.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-8s] Every town streetlight behind them snaps blazing bright golden with a joyous power-on chime. Brenda slips on cheap sunglasses waving her "ARUBA" boarding pass casually flicking a tiny crumpled "$4.50" pile into the empty steel vault: "Power paid. Fryer fixed. Rest is severance — left $4.50 in the vault." [8-15s] Whip-pan up to Rex crying laughing tossing shiny confetti from his chopper: "She actually fixed the city and bounced to Aruba!"
Audio: Power-grid surge back on, celebratory cash chime, tiny paper flutter landing in echoey vault, Brenda cool satisfied monotone, Rex hysterical cheering.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-5s] Jetliner roars softly upward across the golden sunset. Instantly, zero pause, Redline slaps a neon "2028" sticker on his chest pointing fiercely at the tiny $4.50 bill: "Launching my 2028 campaign to protect that four-fifty!" [5-10s] Max pops up slapping his own podium scrambling for the crumpled cash: "Launching MINE to tax his hat!" [10-15s] Snap-zoom straight onto Rex's maniacal winking toothy grin holding the sparking mic before crisp VHS static cuts clean: "Same idiots, fresh signs — SEE YOU IN SEASON 2!"
Audio: Distant jet whoosh, crisp sticker slap, cartoonish tug-of-war struggle, Rex booming winking sign-off, classic VHS channel-flip click out.
```
