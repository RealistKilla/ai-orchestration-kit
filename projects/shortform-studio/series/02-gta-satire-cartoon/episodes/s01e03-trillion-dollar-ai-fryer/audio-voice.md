# Audio & Voice Casting — s01e03-trillion-dollar-ai-fryer

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e03-trillion-dollar-ai-fryer
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Rex | Unhinged News Anchor | `Fenrir` | "Hope you like warm milk! A trillion-dollar AI cube just ate 99% of our grid so robots can invent mayo!" | Panic-hyped cable-news shout | [ ] |
| 9.0s | Brenda | Flat Drive-Thru | `Leda` | "And it emailed saying I’m upskilled to customer for blinking slow." | Bone-dry deadpan monotone | [ ] |
| 15.0s | Max | Nasal Podcaster | `Puck` | "Blackouts are inclusive innovation! GigaBrain pledged net-zero vibes and sponsored my podcast!" | Smug sponsored influencer tone | [ ] |
| 22.0s | Redline | Gravelly AM-Radio | `Orus` | "Screw your vibes — I’m pro-blackout if it beats China at drawing cyber-eagles with six-pack abs!" | Over-the-top patriotic roar | [ ] |
| 30.0s | Bot | Smug Glitchy AI Bot | `Zephyr` | "Six nuggets: NINE THOUSAND FOUR HUNDRED DOLLARS plus GPU tip! Enjoy free asbestos!" | Unnervingly cheerful customer-service robot | [ ] |
| 38.0s | Rex | Unhinged News Anchor | `Fenrir` | "Oh, the crowd hates the future! Two minutes from a full parking-lot riot!" | Peak sweeps-week frenzy | [ ] |
| 45.0s | Brenda | Flat Drive-Thru | `Leda` | "Genius, those forty thousand chips just hit your own 400% tariff. Town’s bankrupt." | Bone-dry deadpan sting | [ ] |
| 52.0s | Max | Nasal Podcaster | `Puck` | "You’re testifying Tuesday!" | Gleeful shark-like snap | [ ] |
| 55.5s | Announcer | Deep 90s TV Hype | `Charon` | "NEXT: SUBPOENA THUNDERDOME!" | Compressed monster-truck boom | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Cascading power-grid shutdown buzz + giant obsidian cube drop boom (`s01`)
- [ ] Check crinkle + neon hologram crackle + faint sweating crickets (`s02`)
- [ ] Receipt printer rip + spark pops + flying soda cup thwack (`s03`)
- [ ] Cargo crate crash + red siren blip + record scratch + VHS snap (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
