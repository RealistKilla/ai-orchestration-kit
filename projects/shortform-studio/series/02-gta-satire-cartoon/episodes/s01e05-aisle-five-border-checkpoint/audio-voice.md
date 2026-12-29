# Audio & Voice Casting — s01e05-aisle-five-border-checkpoint

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e05-aisle-five-border-checkpoint
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Redline | Gravelly AM-Radio | `Orus` | "HALT! Those avocados look undocumented — drop the guac!" | Over-acted tactical trooper yell | [ ] |
| 7.5s | Brenda | Flat Drive-Thru | `Leda` | "It’s 2 PM, you’re wearing night-vision goggles, and that’s Mrs. Kowalski’s insulin." | Bone-dry minimum-wage sigh | [ ] |
| 15.0s | Max | Nasal Podcaster | `Puck` | "From kale to oat milk, this is a borderless Sanctuary Aisle!" | Heroic TED-Talk flourish | [ ] |
| 22.5s | Redline | Gravelly AM-Radio | `Orus` | "Yeah, until somebody brings a squeaky cart past your velvet rope!" | Gruff sarcastic scoff | [ ] |
| 30.0s | Max | Nasal Podcaster | `Puck` | "Love you spiritually, guys — bathroom’s zoned for equity podcasts only. Security!" | Sweating polite panic | [ ] |
| 38.0s | Rex | Unhinged News Anchor | `Fenrir` | "TWELVE SECONDS to fold faster than a cheap lawn chair!" | Peak triumphant cackle | [ ] |
| 45.0s | Brenda | Flat Drive-Thru | `Leda` | "Supply trucks blacklisted us. We’re down to expired pickles." | Dry monotone shrug | [ ] |
| 51.0s | Rex | Unhinged News Anchor | `Fenrir` | "MARTIAL LAW IN FROZEN FOODS!" | Unhinged cable siren shout | [ ] |
| 55.5s | Announcer | Deep 90s TV Hype | `Charon` | "NEXT: HR APOCALYPSE!" | Compressed monster-truck boom | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Megaphone feedback + radio chirp + cardboard box squeak (`s01`)
- [ ] Scissors snip + harp flourish + drone buzz + sarcastic rimshot (`s02`)
- [ ] Heavy plant-pot scrape + stopwatch ding + studio laugh (`s03`)
- [ ] Air-brake hiss + truck reverse beeps + siren strobe + VHS snap (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
