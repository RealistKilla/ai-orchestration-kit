# Audio & Voice Casting — s01e06-culture-war-hr-apocalypse

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e06-culture-war-hr-apocalypse
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Redline | Gravelly AM-Radio | `Orus` | "Zero D’s, zero E’s, zero I’s allowed! Patriots don’t read vowels!" | Triumphant unhinged shout | [ ] |
| 7.5s | Brenda | Flat Drive-Thru | `Leda` | "Eggs hit thirty-one dollars, boss. Banning E laid zero chickens." | Deadpan monotone needle | [ ] |
| 15.0s | Max | Nasal Podcaster | `Puck` | "Before unlocking that burrito, finish eleven hours of Culinary Privilege slides!" | Syrupy condescending HR smile | [ ] |
| 22.5s | Redline | Gravelly AM-Radio | `Orus` | "He’s starving and you’re quizzing him on tortilla feelings?!" | Outraged barking disbelief | [ ] |
| 30.0s | Rex | Unhinged News Anchor | `Fenrir` | "BREAKING! Leaked logs prove BOTH clowns bought EggCorp stock before the $31 hike!" | Explosive gotcha-broadcast yell | [ ] |
| 38.5s | Redline | Gravelly AM-Radio | `Orus` | "Uh — blind retirement trust!" | Sweating panicked cover-up | [ ] |
| 41.5s | Max | Nasal Podcaster | `Puck` | "Mine was empathetic hedging!" | Nervous shrill spin | [ ] |
| 45.0s | Brenda | Flat Drive-Thru | `Leda` | "Funny how neither hates the OTHER guy’s portfolio. You’re both texting Rex?" | Bone-dry roast | [ ] |
| 52.5s | Redline | Gravelly AM-Radio | `Orus` | "Fire up the bots!" | Conspiratorial low whisper | [ ] |
| 55.5s | Announcer | Deep 90s TV Hype | `Charon` | "NEXT: THE FAKE-NEWS BOT FARM!" | Compressed monster-truck boom | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Neon crackle + giant foam letter rip + price-gun click (`s01`)
- [ ] Projector hum + clicker ding + loud stomach rumble (`s02`)
- [ ] PA shriek + breaking-news sting + cartoon gulp (`s03`)
- [ ] Phone tap-tap + send whoosh + record scratch + VHS snap (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
