# Audio & Voice Casting — s01e07-fake-news-bot-farm

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e07-fake-news-bot-farm
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Redline | Gravelly AM-Radio | `Orus` | "Make bots say Max eats plastic straws!" | Comically bad muffled disguise voice | [ ] |
| 5.5s | Max | Nasal Podcaster | `Puck` | "Make bots say Redline’s hair runs on Russian solar!" | Conspiratorial paranoid whisper | [ ] |
| 11.0s | Rex | Unhinged News Anchor | `Fenrir` | "Love bipartisan business, boys!" | Gleeful double-dealing chuckle | [ ] |
| 15.0s | Rex | Unhinged News Anchor | `Fenrir` | "In six minutes, ninety percent of town traffic is fake accounts calling each other paid bots!" | Breathless ratings euphoria | [ ] |
| 23.5s | Brenda | Flat Drive-Thru | `Leda` | "Even my toaster ad accused me of being a psy-op." | Bone-dry deadpan disbelief | [ ] |
| 30.0s | Redline | Gravelly AM-Radio | `Orus` | "Why are MY bots roasting my crypto rug-pull?!" | Panicked outraged bark | [ ] |
| 35.0s | Max | Nasal Podcaster | `Puck` | "Mine posted dad’s hedge-fund invoice!" | Shrill mortified shriek | [ ] |
| 39.5s | Rex | Unhinged News Anchor | `Fenrir` | "Abort! They became brutally honest!" | Pure terror broadcast yell | [ ] |
| 45.0s | Brenda | Flat Drive-Thru | `Leda` | "Your rogue bots just doxxed the thirty-million-dollar vault under your golf donut." | Deadpan bomb drop | [ ] |
| 52.0s | Max | Nasal Podcaster | `Puck` | "Crash the summit!" | Dramatic smug revenge snap | [ ] |
| 55.5s | Announcer | Deep 90s TV Hype | `Charon` | "NEXT: MAR-A-DONUT!" | Compressed monster-truck boom | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Lever clank + cash bag thud + spinning server fans (`s01`)
- [ ] Machine-gun notification pings + tiny toaster ding (`s02`)
- [ ] Server alarm + electric arc + fire extinguisher spray (`s03`)
- [ ] Cell tower collapse + GPS ping + glasses glint chime + VHS snap (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
