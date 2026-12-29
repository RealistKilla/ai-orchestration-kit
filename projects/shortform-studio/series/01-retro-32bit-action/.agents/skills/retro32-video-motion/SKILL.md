---
name: retro32-video-motion
description: >-
  Writes 3 to 5 second Image-to-Video (I2V) motion prompts for Kling AI,
  Google Veo 3/3.1, Runway, and Wan tailored to keep 32-bit PS1 low-poly
  geometry rigid and crunchy instead of morphing into smooth modern CGI. Use
  when animating keyframes for series/01-retro-32bit-action.
---

# Retro 32-Bit Video Motion Prompts

High motion weights cause modern AI video engines to "fix" jagged polygons into smooth mushy CGI. Keep motion controlled, mechanical, and camera-driven.

## Model Selection Matrix
- **Kling AI (Default Workhorse):** Best for rigid mechanical movement, door breaches, firing weapons, and locking low-poly characters across shots via `Elements` / reference frames. Use **low-to-moderate motion intensity**.
- **Google Veo 3 / 3.1:** Best for moody corridor tracking shots, heavy industrial steam/sparks, and native crunchy ambient SFX.
- **Runway / Wan:** Good for quick alternate takes or stylized muzzle-flash/debris bursts.

## Golden Motion Rules
1. **Always use Image-to-Video (I2V)** from a verified `retro32-visual-prompts` keyframe.
2. **Short Clips (`3–5s`):** Cut every `1.5–3.5s` in editing anyway — long AI clips drift and smooth out.
3. **Describe Mechanical Motion, Not Polish:** Explicitly include *"rigid low-poly animation, blocky textures stay intact, vertex wobble, choppy retro game engine motion, fixed sharp edges"*.
4. **Prevent Realism Creep:** Add *"no photorealism, no smooth lighting transitions"* inside negative prompt fields whenever supported.

## Signature Camera Cheat Sheet
- **FPS Corridor Glide:** *"First-person retro game camera glides rapidly forward down rusted corridor, slight rhythmic bob, weapon held steady bottom center, flickering emergency red light."*
- **Door Breach Whip Pan:** *"Steel door bursts inward into rigid blocky debris chunks, quick handheld whip pan left to reveal silhouette standing in thick fog, chunky pixel smoke sprites."*
- **Endoskeleton Scan Orbit:** *"Slow ominous low-angle push-in toward boxy chrome robot in orange foundry glow, head snaps sharply toward camera, glowing red pixel eyes brighten."*
- **Reload / Weapon Beat:** *"Quick vertical jerk upward mimicking retro pump-action recoil, orange flat muzzle flash illuminates walls for two frames, smoke billboard sprite rises."*

## Output Format
Populate the **I2V Motion Prompt** and **Model / Motion Setting** columns in the episode's `prompts.md`.
