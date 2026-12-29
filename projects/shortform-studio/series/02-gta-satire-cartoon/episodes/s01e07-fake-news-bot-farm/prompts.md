# Prompts — s01e07-fake-news-bot-farm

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

### `s01` (0.0–15.0s) — HOOK (Double-Deal in Rex's Basement)
- **Characters:** `rex`, `redline`, `max`
- **Prompt:** Dark comedic 9:16 vertical concrete basement shot under glowing red server racks: in the center grins Rex Blitzer stuffing two huge green cash bags under his electric-blue suit jacket; left stands Captain Redline wearing a tiny obvious fake black handlebar mustache over his jaw; right leans Manifesto Max wearing a goofy backwards camo cap over his glasses holding a brown envelope. Neon wall tag reads 'BOTH PAID'. Keep all three faces, disguises, and cash bags inside the 9:16 universal safe zone.

### `s02` (15.0–30.0s) — ESCALATION (Digital Chernobyl Group Chat)
- **Characters:** `rex`, `brenda`
- **Prompt:** Vibrant chaotic 9:16 vertical sunset shot outside Channel 04: a blazing strip-mall cell tower erupts with crisp comic notification bubbles reading 'BOTS: 90%' and 'PSY-OP!'; Rex Blitzer spreads both arms proudly laughing into a sparking microphone while deadpan Brenda stands foreground left holding up a tiny cracked glowing flip-phone with tired half-closed eyelids. Keep both faces, tower, and phone inside the 9:16 universal safe zone.

### `s03` (30.0–45.0s) — CLIMAX (Bots Roast Their Own Bosses)
- **Characters:** `redline`, `max`, `rex`
- **Prompt:** Wild neon-purple 9:16 vertical server-room meltdown: overloaded server racks rattle shooting purple lightning sparks and floating holographic red stamps reading 'OUTRAGE: ERR'; Captain Redline and Manifesto Max panic covering their faces as Rex Blitzer frantically aims a red foam fire extinguisher straight at the sparking switchboard. Keep all three faces, extinguisher, and error sign inside the 9:16 universal safe zone.

### `s04` (45.0–60.0s) — DEADPAN TWIST & CLIFFHANGER (Hole 9 Map Pin)
- **Characters:** `brenda`, `redline`, `max`
- **Prompt:** Bold sunset 9:16 vertical wide shot: behind a smoking bent cell tower, a giant glowing billboard displays a crisp neon map pin over a golden pink frosted donut labeled 'HOLE 9 VAULT'; foreground left calm Brenda points lazily at the map beside red-faced sweating Captain Redline, while Manifesto Max pushes his round glasses up menacingly grinning. Keep all three faces, map donut, and text inside the 9:16 universal safe zone.

---

## Gemini Omni 1.2 Flash — 15-Second Motion & Native Audio Prompts

*(Pass approved `s0X_v*.jpg` as `--start-frame` plus shot character anchors as `--ref-image`. Bind by natural language — no `<FIRST_FRAME>` tags!)*

### `s01` Omni Motion + Audio (15s)
```text
[0-6s] Snap in from VHS click and humming basement servers. Redline tilts forward adjusting his comically crooked fake mustache sliding cash left: "Make bots say Max eats plastic straws!" [6-11s] Pan right to Max whispering suspiciously under a backwards camo cap: "Make bots say Redline’s hair runs on Russian solar!" [11-15s] Rex hugs both cash bags grinning wickedly straight at camera flipping a big red switch: "Love bipartisan business, boys!"
Audio: VHS click, heavy basement server hum, zipper stuffing cash, big metallic lever clank, terrible fake-voice whispers, Rex greedy booming cackle.
```

### `s02` Omni Motion + Audio (15s)
```text
[0-8s] Thousands of comic pop-up bubbles shoot from the glowing tower bursting rapidly with notification pings as Rex pumps both fists cheering: "In six minutes, ninety percent of town traffic is fake accounts calling each other paid bots!" [8-15s] Deadpan zoom onto Brenda squinting at a tiny angry toast popup on her flip-phone: "Even my toaster ad accused me of being a psy-op."
Audio: Avalanche of rapid notification pings, buzzing modem static, Rex manic proud yell, Brenda flat deadpan sigh.
```

### `s03` Omni Motion + Audio (15s)
```text
[0-5s] Server racks roar purple shooting sparks onto Redline as he swats a glowing popup screaming: "Why are MY bots roasting my crypto rug-pull?!" [5-10s] Max clutches both cheeks staring at his buzzing phone in terror: "Mine posted dad’s hedge-fund invoice!" [10-15s] Rex blasts white foam wildly across the smoking switchboard shrieking: "Abort! They became brutally honest!"
Audio: Overheating siren alarm, electrical zap storm, fire extinguisher hiss, overlapping panicked yelling.
```

### `s04` Omni Motion + Audio (15s)
```text
[0-8s] Tower collapses in shower of sparks, dead quiet except a crisp GPS ping. Brenda calmly points at the glowing donut map pin behind them: "Your rogue bots just doxxed the thirty-million-dollar vault under your golf donut." [8-12s] Max pushes his round glasses up with a menacing glint as Redline panics: "Crash the summit!" [12-15s] Hard VHS static wipe to flashing title card "NEXT: MAR-A-DONUT!" with booming announcer voice.
Audio: Metallic crash, spark crackle, crisp GPS sonar ping, Brenda dry deadpan sting, dramatic anime-glasses glint chime, VHS static snap into booming announcer.
```
