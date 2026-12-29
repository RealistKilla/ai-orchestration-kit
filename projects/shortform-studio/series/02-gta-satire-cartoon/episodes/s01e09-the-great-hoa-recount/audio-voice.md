# Audio & Voice Casting — s01e09-the-great-hoa-recount

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e09-the-great-hoa-recount
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Redline | Gravelly AM-Radio | `Orus` | "Two IDs, truck title, and thirty push-ups to vote!" | Hardline boot-camp shout | [ ] |
| 7.5s | Max | Nasal Podcaster | `Puck` | "Simply submit a fourteen-day ranked-choice smart-fridge interpretive dance!" | Over-cheery bureaucratic absurdism | [ ] |
| 15.0s | Rex | Unhinged News Anchor | `Fenrir` | "Both clowns buried at nine percent — mystery write-in leads at EIGHTY-TWO!" | Explosive election-night roar | [ ] |
| 23.0s | Redline | Gravelly AM-Radio | `Orus` | "RIGGED!" | Purple-faced bark | [ ] |
| 25.0s | Max | Nasal Podcaster | `Puck` | "Russian disinformation against my vibes!" | High-pitched meltdown | [ ] |
| 30.0s | Max | Nasal Podcaster | `Puck` | "Voters didn’t get us — lock the box in concrete for their safety!" | Solemn civic-duty hypocrisy | [ ] |
| 37.5s | Redline | Gravelly AM-Radio | `Orus` | "Amen! Nothing saves democracy like ditching ballots when we lose!" | Warm proud buddy roar | [ ] |
| 45.0s | Brenda | Flat Drive-Thru | `Leda` | "I didn’t run. They wrote ‘tired lady with receipt.’ Vault opens in five." | Flat deadpan victory lap | [ ] |
| 51.5s | Rex | Unhinged News Anchor | `Fenrir` | "MIDNIGHT SHOWDOWN!" | Peak season-finale hype | [ ] |
| 55.5s | Announcer | Deep 90s TV Hype | `Charon` | "NEXT: FINALE!" | Compressed monster-truck boom | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Washing machine tumble + metal clank + fridge chime (`s01`)
- [ ] Election brass hit + slide whistle + dropped clipboard clatter (`s02`)
- [ ] Cement mixer churn + cheesy patriotic violin swell (`s03`)
- [ ] Tarp whip + echoing clock tick + record scratch + VHS snap (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
