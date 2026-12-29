# Post-Production & Audio — epXXX-slug

## Anti-Slop PS1 Crunch Pass
Run on each raw clip (requires FFmpeg):
```powershell
python series/01-retro-32bit-action/scripts/ps1_crush.py assets/raw/clip01.mp4 assets/exports/clip01_ps1.mp4
```

## Edit Checklist (CapCut / DaVinci / Premiere)
- [ ] Canvas set to `1080×1920`, timeline exported clean (no watermark)
- [ ] Cuts land every `1.5–3.5s` on beat/SFX hits
- [ ] Nearest-neighbor blocky pixels intact (do NOT apply smooth blur/denoise)
- [ ] Subtle CRT scanlines + slight chromatic aberration overlay
- [ ] Retro HUD (`HP`, `AMMO`, radar, target box) kept strictly inside safe zones

## Audio Checklist
- [ ] Voiceover (Chatterbox / VoiceStudio) downsampled / bitcrushed to `11–16 kHz` + high-pass `250 Hz`
- [ ] Crunchy 16-bit SFX layered (gunshot, brass shell, boot stomp, UI blip, CRT hum)
- [ ] Royalty-free industrial / MIDI-metal synth loop ducked `-8 dB` under voice/SFX
- [ ] Peak audio normalized around `-1 dBTP` / `-14 LUFS`
