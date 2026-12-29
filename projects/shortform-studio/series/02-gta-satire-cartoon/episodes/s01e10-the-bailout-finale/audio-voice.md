# Audio & Voice Casting — s01e10-the-bailout-finale

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e10-the-bailout-finale
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Rex | Unhinged News Anchor | `Fenrir` | "Five wanted stars, ten seconds to midnight! Jet-cart vs. matcha-mech!" | Absolute peak climax scream | [ ] |
| 7.5s | Redline | Gravelly AM-Radio | `Orus` | "That bailout’s MINE!" | Afterburner bellow | [ ] |
| 11.0s | Max | Nasal Podcaster | `Puck` | "Back off, Grandpa Tariff!" | Cardboard-mech shriek | [ ] |
| 15.0s | Brenda | Flat Drive-Thru | `Leda` | "Excuse me. Still on shift — scanning this dumb receipt." | Completely unbothered shift-worker tone | [ ] |
| 22.5s | Redline | Gravelly AM-Radio | `Orus` | "Wait, Brenda, remember I respected your lunch breaks?!" | Desperate brown-nosing grin | [ ] |
| 26.5s | Max | Nasal Podcaster | `Puck` | "I wrote a poem about your apron!" | Frantic groveling pitch | [ ] |
| 30.0s | Brenda | Flat Drive-Thru | `Leda` | "Power paid. Fryer fixed. Rest is severance — left $4.50 in the vault." | Cool mic-drop legend | [ ] |
| 38.5s | Rex | Unhinged News Anchor | `Fenrir` | "She actually fixed the city and bounced to Aruba!" | Crying-laughing finale roar | [ ] |
| 45.0s | Redline | Gravelly AM-Radio | `Orus` | "Launching my 2028 campaign to protect that four-fifty!" | Instant manic campaign energy | [ ] |
| 49.5s | Max | Nasal Podcaster | `Puck` | "Launching MINE to tax his hat!" | Equal frantic campaign energy | [ ] |
| 53.0s | Rex | Unhinged News Anchor | `Fenrir` | "Same idiots, fresh signs — SEE YOU IN SEASON 2!" | Huge winking showman finale | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Rocket roar + laser beam clash + chopper blades (`s01`)
- [ ] Barcode beep + heavy steel vault clunk + sparkling chime (`s02`)
- [ ] City power-up chime + tiny coin clink + chopper confetti burst (`s03`)
- [ ] Jet roar + sticker slap + VHS channel-click sign-off (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
