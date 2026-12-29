# Prompts — s01e03-trillion-dollar-ai-fryer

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
- *(Optional cameo note: Add `gigabrain` (`assets/characters/05-baron-gigabrain.jpg`) once image quota resets if you want Baron Sterling visible inside the `GigaBrain 9000` holographic billboard in `s01` and `s04`.)*

---

## Keyframe Prompts (Starting Frames for `workflows/episode_keyframe_loop.py`)

### `s01` (0.0–15.0s) — HOOK (Roof Cube & Town Blackout)
- **Characters:** `rex`, `brenda`
- **Prompt:** Dramatic wide 9:16 vertical golden-hour shot outside Mega-Mart: a colossal glowing obsidian server cube labeled 'GIGABRAIN 9000' rests crushing the giant pink frosted donut roof sign as city streetlights go dark behind; foreground left Rex Blitzer shouts into a sparking microphone illuminated by phone glow beside deadpan Brenda holding a crumpled white dismissal slip in her mustard-yellow polo. Keep both faces, cube sign, and slip inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (Both Sides Sell Out to Big Tech)
- **Characters:** `max`, `redline`
- **Prompt:** Bold energetic 9:16 vertical two-shot beneath glowing cyan vents of a dark AI server wall during sunset blackout: Manifesto Max waves a pastel banner reading 'NET-ZERO VIBES' while sneaking a glowing fat paper check labeled '$200K' into his teal scarf; Captain Redline flexes furiously beside a glowing orange neon hologram of a muscular bald eagle, gripping a tiny flashlight. Keep both faces, banner, check, and hologram inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (Hallucinating Drive-Thru Bot Riot)
- **Characters:** `brenda`, `rex`
- **Prompt:** Chaotic 9:16 vertical drive-thru scene in twilight blackout lit by harsh neon: a gleaming white-and-cyan cartoon AI Drive-Thru Bot screen grins maniacally inside the window spitting sparks and a curly receipt marked '$9,420'; paper soda cups fly past in mid-air while Rex Blitzer yells excitedly into a sparking microphone in the foreground and Brenda watches calmly from the dark side edge holding a coffee cup. Keep bot screen, Rex, Brenda, and receipt strictly inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & CLIFFHANGER (Tariff Self-Own)
- **Characters:** `redline`, `max`, `brenda`
- **Prompt:** Comedic 9:16 vertical golden-hour wide shot: a giant wooden parachuting cargo crate stenciled '40,000 AI CHIPS' sits cracking the parking lot beneath a flashing red digital billboard reading 'DEFICIT BOOM'; deadpan Brenda points lazily at it beside stunned wide-eyed Captain Redline, while Manifesto Max grins evilly on the right raising a bright blue subpoena clipboard. Keep all three faces, crate text, and billboard inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-8s] Snap in from VHS static click and heavy bass boom. The giant glowing obsidian "GIGABRAIN 9000" cube settles humming onto Mega-Mart's roof as streetlights click dark behind them in a rapid wave. Rex waves his sparking mic illuminated by harsh phone-light screaming breathlessly: "Hope you like warm milk! A trillion-dollar AI cube just ate 99% of our grid so robots can invent mayo!" [8-15s] Deadpan pan to Brenda blinking once holding up her pink-slip email printout: "And it emailed saying I’m upskilled to customer for blinking slow."
Audio: VHS click, booming server drop thud, cascading power-down clicks, low ominous server hum, Rex manic cable-news yell, Brenda flat exhausted monotone.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-7s] Dim cyan server glow lights both rivals nose-to-nose. Max smugly tucks the glowing $200K check into his scarf while waving his pastel banner enthusiastically: "Blackouts are inclusive innovation! GigaBrain pledged net-zero vibes and sponsored my podcast!" [7-15s] Whip-pan zoom to Redline flexing hard under his mirrored aviators beside the crackling neon eagle hologram waving his flashlight: "Screw your vibes — I’m pro-blackout if it beats China at drawing cyber-eagles with six-pack abs!"
Audio: Low electric transformer hum, crisp paper check crinkle, holographic zap, Max smug lecturing snark, Redline booming chesty bravado.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-8s] Sparks fly off the glowing Drive-Thru Bot screen as it bounces cheerfully spitting curling receipts reading "$9,420" while angry soda cups splash off the glass: "Six nuggets: NINE THOUSAND FOUR HUNDRED DOLLARS plus GPU tip! Enjoy free asbestos!" [8-15s] Fast punch-in on Rex Blitzer grinning wildly dodging a flying straw as sirens wail behind him: "Oh, the crowd hates the future! Two minutes from a full parking-lot riot!"
Audio: Cheery robotic chime, rapid receipt-printer buzz, electrical spark crackles, splattering soda cups, distant shouting crowd, Rex peaking cable-news overdrive.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-7s] Massive crate slams down with cartoon dust cloud and red siren strobes spinning wildly across Redline's own forgotten tollbooth. Record scratch into flat silence as Brenda points lazily at the smoking crate: "Genius, those forty thousand chips just hit your own 400% tariff. Town’s bankrupt." [7-12s] Redline's jaw drops completely off his aviators while Max snaps open a glowing blue subpoena pad grinning like a shark: "You’re testifying Tuesday!" [12-15s] Hard VHS static wipe to flashing title card "NEXT: SUBPOENA THUNDERDOME!" with booming announcer voice.
Audio: Parachute whoosh, crate crash boom, siren blare, sharp record scratch, Brenda flat deadpan, Max smug villain snap, VHS static into booming 90s announcer.
```
