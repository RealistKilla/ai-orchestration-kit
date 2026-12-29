# Script — s01e01-lame-duck-tariff-wall

- **Title:** Season 1, Part 1 — **The Lame-Duck Tariff Wall**
- **Target Duration:** 60s (**8 × 6–10s** One-Shot Sitcom Formula on Gemini Omni 1.2 Flash at **720p** — `$4.20` flat, same as `4 × 15s`)
- **Synopsis Source:** [`brief.md`](brief.md) · [`../../SEASON_01_SYNOPSIS.md`](../../SEASON_01_SYNOPSIS.md)
- **Stage:** keyframes approved (5 reusable camera setups ready; awaiting spend-cap check before 720p render)
- **Equal-Opportunity & Monetization Check:** [x] Fictional tropes only  [x] Both sides roasted equally  [x] No slurs/hate speech  [x] Cartoon slapstick only  [x] No election misinfo

## Reusable Camera Setups (Sitcom Shot / Reverse-Shot — Zero `last_frame` Chaining)
- **Setup A (`setup_a_rex_chopper.jpg`):** Rex strapped inside open `CH 04` chopper door, clean sunset sky + palm silhouettes.
- **Setup B (`setup_b_redline_cart.jpg`):** 3/4 shot facing screen-right — Redline in real-wheeled orange golf cart beside `TARIFF 400%`, camp stove on hood, Sharpie on wheel.
- **Setup C (`setup_c_max_hover.jpg`):** 3/4 counter-angle facing screen-left — Max hovering on green iced-matcha jetpack with `SUBPOENA` folders + `$18` iced latte.
- **Setup D (`setup_d_rivals_twoshot.jpg`):** Tight two-shot in empty sunset lot — Redline left (orange golf cart behind), Max right (glasses intact, dropped blue folders).
- **Setup E (`setup_e_brenda_window.jpg`):** Deadpan Brenda at drive-thru window holding crumpled `$30M` coffee receipt; rivals behind.

## Beat Sheet (Dual-Track, 9:16 Safe Zone — 8 × 6–10s = 60s)

| Time | Shot (Setup) | Visual / Locked Camera (9:16 Safe Zone) | Spoken Audio / SFX | On-Screen Text (Max 5 words) |
|---|---|---|---|---|
| 0.0–7.0s | `s01` (Setup A) | Locked chopper shot: Rex waves his sparking handheld mic inside the open `CH 04` door over clean sunset sky and palm silhouettes. | Rex: "Breaking news! After losing the council last night, Captain Redline just put a four hundred percent tariff on Mega-Mart." | `TARIFF: 400%` |
| 7.0–15.0s | `s02` (Setup B) | Locked golf-cart shot facing screen-right: Redline taps his black Sharpie on the wheel beside `TARIFF 400%` as smoke curls from the hood camp stove. Ends on bubbly green fizz overhead; he glances up-right annoyed. | Redline: "The council can vote all they want, pal — my Sharpie still works, and foreign groceries pay extra." | `SHARPIE LAW` |
| 15.0–23.0s | `s03` (Setup C) | Locked counter-angle facing screen-left: Max hovers on his bubbling green iced-matcha jetpack holding blue `SUBPOENA` folders and his `$18` latte cup, lecturing smugly. | Max: "You lost the election, Redline. You can't tax a parking lot by executive order — expect nineteen subpoenas." | `19 SUBPOENAS` |
| 23.0–31.0s | `s04` (Setup B) | Cut back to locked golf-cart shot (clear sky, zero aircraft in frame): Redline points his black Sharpie toward screen-right sarcastically beside the flat blue-flame hood stove. At 6.5s, off-screen news-chopper rotor wash and pulsing red strobe sweep across him as he glances up (cutting cleanly to `CH 04` in `s05`). | Redline: "Says the guy sipping an eighteen-dollar organic latte. Funny how it's only inflation when my side does it." | `$18 LATTE` |
| 31.0–37.0s | `s05` (Setup A) | Cut back to locked chopper shot: flashing red news strobe reflects off the `CH 04` fuselage as Rex shouts urgently into his sparking mic. | Rex: "Hold everything! The court just overturned the tariffs and ordered a thirty million dollar refund!" | `$30M REFUND` |
| 37.0–43.0s | `s06` (Setup C) | Cut back to locked Max hover shot: his smug frown flips to a greedy grin as he tosses the blue `SUBPOENA` folders downward out of frame. | Max: "Justice at last! Quick, where do I register my nonprofit?" | `MY NONPROFIT` |
| 43.0–50.0s | `s07` (Setup D) | Locked tight two-shot: Redline shoves Max playfully (Max keeps round glasses firmly on!). Drive-thru intercom *beep* cuts in at 5.5s; both snap heads left. | Redline: "Back off — if anyone's mismanaging thirty million dollars, it's me." | `WAIT... BEEP` |
| 50.0–60.0s | `s08` (Setup E) | Locked drive-thru window shot: deadpan Brenda holds up the crumpled `$30M` coffee receipt. Rivals scramble forward yelling; Brenda slides the glass window shut with a solid *THUNK* at 8.8–10s. | Brenda: "County refund printer jammed, so thirty million printed on my coffee receipt. Nobody gets it till my fryer's fixed." Redline & Max: "Give me that receipt!" | `PART 2 NEXT` |

## Production Notes
- **Zero drift chaining:** `chain_from_prev: false`, `use_master_refs: false`, `entering_characters: []` on every shot — every clip starts from its clean pre-approved camera setup (`setup_a`–`setup_e`).
- **One hero prop per shot:** No cluttered storefront text fighting background pixels.
- **Clean natural casing:** Natural lowercase `my` / `me` — prevents Omni from spelling 2-letter ALL-CAPS words letter-by-letter.
- **End-card overlay:** Add bold retro `PART 2: THE REFUND PORTAL` card during editing/stitching rather than letting video diffusion hallucinate text on the final frame.

## Lint & Humanizer Check
- [x] Passed `short-humanizer`
- [x] Passed `gtasatire-episode-writer` safety checklist
- [x] User-approved dialogue word-for-word (split cleanly across 8 sitcom cuts)
