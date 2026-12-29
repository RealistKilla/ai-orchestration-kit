# Voice & Audio Profile — GTA-TV Satire Cartoon

## Comedy Voice
- **Bombastic vs. Deadpan Contrast:** Alternate screaming, breathless cartoon fanaticism with bone-dry minimum-wage apathy.
- **Fast Rapid-Fire Cadence:** Short exclamations, interrupted sentences, punchy buzzword stacks, zero rambling speeches.
- **Never Preach:** If a line sounds like an op-ed or a Twitter lecture, cut it and replace it with a visual gag or a dumber metaphor.

## Casting Profiles (Gemini Omni Native + Gemini 3.8 Flash TTS / Local Fallback)
- **Primary video + dialogue:** **Gemini Omni 1.2 Flash** (`audio_mode: "omni_native"` via `scripts/gemini_omni_client.py`) generates synchronized speech, lip-sync, and cartoon SFX directly per 15-second clip.
- **Free-tier audition & locked recurring voices:** **`scripts/gemini_tts_client.py`** (`gemini-3.8-flash-tts`, free on the Gemini API Free Tier) using the preset Gemini voices listed below (or custom `voice_<id>` created via `gemini-api voices create`).
- **Optional local offline fallback:** **`scripts/tts_chatterbox.py`** (`resemble-ai/chatterbox`) or **VoiceStudio** (`debpalash/VoiceStudio`) using short reference clips for consistent character identity across episodes.

| Character | Delivery Archetype | Gemini Voice | Chatterbox `exag / cfg` |
|---|---|---|---|
| **Captain Redline** | Gravelly hyped-up AM-radio sports caller meets action-figure commercial voice. Fast, loud, chesty. | `Orus` | `0.85 / 0.40` |
| **Manifesto Max** | Over-articulated nasal podcaster/professor voice flipping between smug whisper and frantic megaphone shout. | `Puck` | `0.75 / 0.45` |
| **Brenda (NPC)** | Flat, bored, monotone drive-thru register voice. Minimal inflection. | `Leda` | `0.20 / 0.60` |
| **Rex "Breaking" Blitzer** | Maniacal unhinged 24/7 cable-news anchor shouting at peak overdrive. | `Fenrir` | `0.90 / 0.35` |
| **Baron "GigaBrain" Sterling** | Silky, condescending Silicon Valley TED-Talk tech-bro voice calmly announcing layoffs as "upskilling." | `Zephyr` | `0.55 / 0.55` |
| **GigaBrain Drive-Thru Bot** | Unnervingly cheerful glitching AI customer-service voice cheerfully quoting $9,420 for nuggets. | `Zephyr` | `0.60 / 0.50` |
| **Mega-Corp VIP Lobbyist** | Silky, amused yacht-club oligarch chuckling while carving up town utilities on a napkin. | `Charon` | `0.45 / 0.55` |
| **Mrs. Kowalski** | Raspy, fed-up grandmother muttering bitterly about $31 eggs and idiots blocking the grocery aisle. | `Aoede` | `0.50 / 0.55` |
| **TV Announcer** | Deep thunderous 90s wrestling/monster-truck announcer with slight compression/plate reverb. | `Charon` | `0.70 / 0.45` |

## Signature Cartoon Sound Design
- VHS channel-click / static burst on cold-open & bumper.
- Dramatic record scratch before the deadpan punchline.
- Comic laser zaps, squeaky sneakers, sirens fading in/out, exploding cardboard, angry bird-honks, and crisp pop-up UI dings when outrage meters spike.
