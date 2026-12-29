---
name: retro32-visual-prompts
description: >-
  Generates 9:16 PlayStation 1 and 32-bit low-poly action keyframe prompts for
  Midjourney v6/v7, Flux/ComfyUI (with PS1 LoRA, Depth/Canny ControlNet, and
  IP-Adapter style locking), and Blender PSX blockouts. Use when creating
  static frames or storyboards for series/01-retro-32bit-action.
---

# Retro 32-Bit Visual Prompts

Modern AI video models default to hyper-realism. Always start with a rock-solid, authentic **9:16 low-poly static keyframe** before animating.

## Reference Tokens
Read [style-tokens.md](./references/style-tokens.md) for hardware keywords, lighting tokens, and negative prompts.

## Three Production Paths
1. **Midjourney v6 / v7 (Fastest)**
   - Always append `--ar 9:16 --style raw`.
   - Use `--sref <hero-frame-url>` across shots in the same episode to lock palette, texture grain, and polygon density.
   - Lower `--stylize` (`50–150`) so Midjourney stops "pretty-fying" textures into modern concept art.
2. **Flux / ComfyUI (Maximum Layout & Style Lock)**
   - Pair a PS1/PSX low-poly LoRA (`weight 0.75–0.95`) with **Depth or Canny ControlNet** (if matching a rough sketch/reference pose) and **IP-Adapter** loaded with your hero episode frame.
   - Render at low native vertical res (e.g., `576×1024` or `720×1280`) — mild pixelation actually improves authenticity before the post crunch pass.
3. **Blender PSX Blockout (Zero AI Geometry Drift)**
   - Build rough silhouettes, add a `Decimate` modifier, use unlit/diffuse-only shaders with `128×128` pixelated textures set to `Closest` (nearest-neighbor) interpolation, add dense black world fog, render a still frame, and feed it into Kling/Veo I2V (or stylize lightly in ComfyUI).

## Workflow
For each shot in the episode's `script.md`:
1. Specify the pillar (`Brutalist Corridor`, `Vigilante Alley`, or `Industrial Foundry`) and camera angle (FPS eye-level, low hero angle, security-cam high corner).
2. Keep the primary subject centered inside the **9:16 safe zone** (leaving room at top/bottom for retro HUD or captions).
3. Write the exact copy-paste keyframe prompt using hardware tokens from [style-tokens.md](./references/style-tokens.md) + the matching negative prompt for Flux/ComfyUI.
4. Save everything into the episode's `prompts.md`.
