# Series Bible — Retro 32-Bit Action

## Logline
Lost 1997 PlayStation 1 cutscenes that never existed — gritty, high-adrenaline, low-poly vertical micro-films blending brutalist sci-fi corridor shooters, rain-soaked 90s street vigilantes, and chrome killer machines.

## Three Visual Pillars (Mix or Cross Over!)
1. **Brutalist Corridor Shooter (Doom Energy)**
   - First-person or tight over-the-shoulder vertical glide.
   - Rusted steel bulkheads, flickering amber warning lights, toxic green pools, jagged industrial pipes.
   - Chunky bottom-center weapon silhouette + minimalist retro HP/AMMO counter inside the safe zone.
2. **Rain-Soaked 90s Vigilante (Punisher Energy)**
   - Wet asphalt alleyways, brick warehouses, sodium-vapor streetlights, trench coat silhouettes, blocky muzzle flashes.
   - Tight door-breach whip pans, hard-cut reloading close-ups, noir shadows with heavy black fog cutoff.
3. **Industrial Foundry Machine (Terminator Energy)**
   - Molten orange foundry glow, dark blue night steel, boxy chrome endoskeleton silhouettes with glowing red pixel eyes.
   - Red CRT target-lock scanline overlay (`SYS_ERR`, `TARGET ACQUIRED`, low-res wireframe readout).

## Signature Color Palettes
- **Foundry:** Molten Amber `#FF6A00`, Cold Steel `#1B2A38`, Endoskeleton Chrome `#9AA8B4`, Alert Red `#FF1E2D`
- **Alley Noir:** Sodium Yellow `#FFB830`, Wet Asphalt `#14191F`, Neon Cyan `#2AF5FF`, Muzzle White `#FFF4CC`
- **Bunker Hell:** Emergency Red `#D62828`, Hazard Green `#48FF4E`, Rusted Iron `#4A2E24`, Deep Fog `#0A0B0E`

## Pacing & Seamless Loop Formulas
- **The Corridor Loop:** Sprint/breach down hallway → muzzle flash blinds frame (`100%` white/red) → snaps straight back to `0.0s` doorway.
- **The Reload Reset:** Empty click (`0 AMMO`) → boss steps out of fog → shell chambers → match-cut back to `0.0s` trigger pull.
- **The Target-Lock Loop:** Red wireframe scan locks onto camera → static glitch burst → reboots to `0.0s` HUD boot chime.

## Core Cast (4 Character Stills Generated)
All reference stills live locally in `assets/characters/` (gitignored binaries; feed into Midjourney `--sref`/`--cref`, ComfyUI IP-Adapter, or Kling `Elements` for episode consistency).

| # | Character | Archetype & Pillar | Visual Anchors | Reference Still |
|---|---|---|---|---|
| 01 | **Unit-07 ("Hellbreacher")** | Brutalist Corridor Marine (Doom energy) | Chunky olive-green & gunmetal power armor, cracked amber-tinted visor, double-barrel retro shotgun, rusted corridor + red emergency bulb | `assets/characters/01-unit07-hellbreacher.jpg` |
| 02 | **"Graveyard"** | Rain-Soaked Street Vigilante (Punisher energy) | Sharp low-poly jaw, slicked black hair, dark charcoal trench coat, black vest with stark white pixelated skull motif *(consider making emblem more geometric before heavy commercial monetization)*, dual tactical pistols | `assets/characters/02-graveyard-vigilante.jpg` |
| 03 | **MK-IV "Scrapper"** | Industrial Chrome Endoskeleton (Terminator energy) | Boxy brushed-chrome skeletal frame, hydraulic pistons, hinged jaw, glowing pixelated red eyes, retro industrial plasma rifle, molten orange foundry catwalk | `assets/characters/03-mk4-scrapper.jpg` |
| 04 | **"Ironjaw"** | Cybernetic Final-Boss Brute | Hulking crimson-skinned & rusted-iron silhouette, bolted steel jawplate, amber glowing eyes, spiked asymmetrical shoulder armor with pixelated wires, rotary chaingun arm, toxic-green chest vents | `assets/characters/04-ironjaw-boss.jpg` |
