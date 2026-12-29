# Audio & Voice Casting — s01e04-subpoena-thunderdome

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e04-subpoena-thunderdome
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Max | Nasal Podcaster | `Puck` | "Order! Answer for the tariff wall and your shady Hot-Sauce Crypto Coin!" | Self-important gavel-slamming yell | [ ] |
| 8.0s | Rex | Unhinged News Anchor | `Fenrir` | "Zero bills being passed, folks, but the fundraising links below are HOT!" | Cynical sweeps-week shout | [ ] |
| 15.0s | Max | Nasal Podcaster | `Puck` | "Why do you hate puppies? Hold on — let my editor add sad piano!" | Fake trembling TikTok drama | [ ] |
| 22.5s | Redline | Gravelly AM-Radio | `Orus` | "Executive Leaf-Blower Privilege! Buy Redline Coin before it rugs!" | Shameless infomercial bellow | [ ] |
| 30.0s | Redline | Gravelly AM-Radio | `Orus` | "I reclaim MY time!" | Veins-bulging roar | [ ] |
| 33.0s | Max | Nasal Podcaster | `Puck` | "Witnesses can’t reclaim time — I reclaim it!" | Shrill overlapping shout | [ ] |
| 38.0s | Rex | Unhinged News Anchor | `Fenrir` | "Zero answers, forty grand raised in fake outrage dollars!" | Hysterical victory yell | [ ] |
| 45.0s | Brenda | Flat Drive-Thru | `Leda` | "While you clipped TikToks, GigaBrain bought the highway and my apartment. Rent doubled." | Flat deadpan slap | [ ] |
| 52.5s | Redline | Gravelly AM-Radio | `Orus` | "Lock the aisles!" | Dramatic tactical bark | [ ] |
| 55.5s | Announcer | Deep 90s TV Hype | `Charon` | "NEXT: AISLE-FIVE BORDER CHECKPOINT!" | Compressed monster-truck boom | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Boxing bell + oversized plastic gavel whack + ketchup packet splat (`s01`)
- [ ] Abrupt sad piano sting + cardboard slam + cash-register ding (`s02`)
- [ ] Rapid buzzer mashing + electric zap + studio applause button (`s03`)
- [ ] Record scratch + drone buzz + glove slam + VHS snap (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
