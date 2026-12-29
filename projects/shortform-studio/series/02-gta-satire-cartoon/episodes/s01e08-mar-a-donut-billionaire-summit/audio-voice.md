# Audio & Voice Casting — s01e08-mar-a-donut-billionaire-summit

## Primary Mode: Gemini Omni 1.2 Flash (`omni_native`)
`episode_state.json` defaults to `"audio_mode": "omni_native"` — each 15-second clip generated via [`scripts/gemini_omni_client.py`](../../../../scripts/gemini_omni_client.py) produces **synchronized speech, lip-sync, and cartoon SFX natively**.

---

## Gemini 3.8 Flash TTS Backup & Audition Table (`scripts/gemini_tts_client.py`)

```powershell
python scripts/gemini_tts_client.py render-episode series/02-gta-satire-cartoon/episodes/s01e08-mar-a-donut-billionaire-summit
```

| Time | Character | Voice Profile | Gemini Voice | Exact Line | Emotion / Delivery Note | Generated? |
|---|---|---|---|---|---|---|
| 0.0s | Redline | Gravelly AM-Radio | `Orus` | "Half a million per glazed cruller keeps the peasants off Hole 9!" | Gaudy country-club swagger | [ ] |
| 8.0s | Rex | Unhinged News Anchor | `Fenrir` | "Forget Congress — tax rates get decided beside the shrimp eagle!" | Dazzled tabloid roar | [ ] |
| 15.0s | Redline | Gravelly AM-Radio | `Orus` | "You called me corrupt, then begged the SAME billionaires in a bow tie?!" | Booming busted-ya roar | [ ] |
| 22.5s | Max | Nasal Podcaster | `Puck` | "It’s strategic philanthropy — same loophole, nicer tweets!" | Squeaky shameless defense | [ ] |
| 30.0s | Billionaire | Smug Yacht Oligarch | `Charon` | "Let ’em yell about bathrooms while we buy the water pipes! Give red a trophy, green a tote bag — works every cycle!" | Silky amused yacht-club billionaire | [ ] |
| 45.0s | Brenda | Flat Drive-Thru | `Leda` | "You leaned on the intercom. Whole town heard you sell their water." | Bone-dry mic-drop | [ ] |
| 51.5s | Rex | Unhinged News Anchor | `Fenrir` | "Snap recall vote RIGHT NOW!" | Breathless breaking frenzy | [ ] |
| 55.5s | Announcer | Deep 90s TV Hype | `Charon` | "NEXT: HOA RECOUNT!" | Compressed monster-truck boom | [ ] |

## SFX & HUD Gags Checklist
- [ ] VHS channel click at `0.0s` and `57.0s` bumper exit
- [ ] Champagne pop + glass clink + fancy harp flourish (`s01`)
- [ ] Towel whip crack + martini glass rattle + comedy gulp (`s02`)
- [ ] Shrimp-tower crash + crystal glass clink + low smooth jazz note (`s03`)
- [ ] Radio beep + chorus of car horns + record scratch + VHS snap (`s04`)
- [ ] Bold yellow-outlined subtitles strictly inside `top 14%–bottom 78%`, `left 6%–right 85%`
- [ ] Parody HUD overlay (`OUTRAGE: 999%`, emoji wanted stars, `CHANNEL 04: BRAINROT TV`)
