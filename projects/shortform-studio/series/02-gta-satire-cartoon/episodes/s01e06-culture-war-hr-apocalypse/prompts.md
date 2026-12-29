# Prompts — s01e06-culture-war-hr-apocalypse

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

### `s01` (0.0–15.0s) — HOOK (Banning the Letters D, E, and I)
- **Characters:** `redline`, `brenda`
- **Prompt:** Bold hilarious 9:16 vertical golden-hour interior shot inside Mega-Mart: Captain Redline swings a grappling hook ripping giant red foam letters 'D', 'E', and 'I' down from a sparking overhead neon sign that now reads 'FRSH GGS'; below on the left, deadpan Brenda points lazily at a giant bright-yellow price sticker reading 'EGGS: $31' sitting on an empty refrigerated rack. Keep both faces, foam letters, and price sticker inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (14-Hour Burrito Sensitivity Audit)
- **Characters:** `max`, `redline`
- **Prompt:** Absurd 9:16 vertical grocery freezer-aisle two-shot: Manifesto Max smiles smugly gesturing with a laser pointer toward a glowing projector slide taped over a locked freezer door labeled 'QUIZ: 14 HRS', holding a towering stack of pastel laminated packets; Captain Redline stands beside him eyes wide in disbelief waving a plastic fork and pointing at the locked frosted glass. Keep both faces, timer, and packets inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (The $31 Egg-Stock Insider Leak)
- **Characters:** `rex`, `redline`, `max`
- **Prompt:** Dramatic comic 9:16 vertical electronics-aisle shot: giant glowing mounted TV wall displays Rex Blitzer grinning maniacally beside a steep green stock chart reading 'EGGCORP +940%' and a bold red stamp 'INSIDER EGG'; right beneath the TVs, Captain Redline and Manifesto Max freeze stiff sweating giant cartoon drops awkwardly hiding bulging wallets behind their backs. Keep all three faces and chart text inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & CLIFFHANGER (Call Rex)
- **Characters:** `brenda`, `redline`, `max`
- **Prompt:** Sharp comedic 9:16 vertical mop-closet shot: Captain Redline and Manifesto Max squeeze awkwardly shoulder-to-shoulder inside a dim yellow janitorial closet furiously typing on glowing burner phones; in the bright foreground doorframe, deadpan Brenda holds her paper coffee cup with half-closed tired eyelids staring blankly at them beside a red sticky note reading 'CALL REX'. Keep all three faces, phones, and note inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-8s] Snap in from VHS click and electric sign sparks. Redline yanks the giant foam letters "D", "E", and "I" flying off the neon rack while flexing furiously: "Zero D’s, zero E’s, zero I’s allowed! Patriots don’t read vowels!" [8-15s] Deadpan pan down to Brenda tapping the glowing yellow "$31" sticker once with her pen: "Eggs hit thirty-one dollars, boss. Banning E laid zero chickens."
Audio: VHS click, ripping Velcro-foam pop, electric neon buzz, Redline booming prideful rant, Brenda flat exhausted clapback.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-8s] Projector fan whirs loudly as Max clicks his pointer cheerfully at the endless bullet-point slide blocking the locked burrito door: "Before unlocking that burrito, finish eleven hours of Culinary Privilege slides!" [8-15s] Smash-zoom to Redline slapping his own forehead waving his empty plastic fork in pure disgust: "He’s starving and you’re quizzing him on tortilla feelings?!"
Audio: Buzzing projector fan, cheerful slide-clicker ding, Max syrupy HR-training tone, Redline stunned outraged yell.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-8s] Loud PA feedback shriek as every store TV flashes Rex Blitzer grinning like a shark beside the blazing "EGGCORP +940%" rocket chart: "BREAKING! Leaked logs prove BOTH clowns bought EggCorp stock before the $31 hike!" [8-15s] Rapid ping-pong cuts on both sweating guilty faces stammering simultaneously: Redline "Uh — blind retirement trust!" Max "Mine was empathetic hedging!"
Audio: Loud PA feedback shriek, breaking-news alarm sting, stock-rocket chime, Rex gleeful roar, double guilty stammering squeaks.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-8s] Record scratch into quiet janitor-closet fluorescent buzz. Brenda stares completely blankly at the two guilty rivals squinting over glowing burner phones: "Funny how neither hates the OTHER guy’s portfolio. You’re both texting Rex?" [8-12s] Redline and Max lock sly whispering grins hitting Send together: "Fire up the bots!" [12-15s] Hard VHS static wipe to flashing title card "NEXT: FAKE-NEWS BOT FARM!" with booming announcer voice.
Audio: Record scratch, quiet fluorescent buzz, rapid phone tapping, Brenda dry deadpan needle, sinister low whisper, VHS static snap into booming announcer.
```
