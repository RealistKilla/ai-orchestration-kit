# Season 1 Master Synopsis — *Sunburn County: The Bailout Wars*

- **Series:** `02-gta-satire-cartoon` (GTA-TV Adult-Animation Political Satire)
- **Format:** 10-part serialized season · **60 seconds per episode** (stitched from **4 × 15-second** Gemini Omni 1.2 Flash clips)
- **Total Season Runtime:** 10 minutes
- **Core Cast:** `redline` (Captain Redline), `max` (Manifesto Max), `brenda` (Deadpan NPC), `rex` (Rex "Breaking" Blitzer)
- **Reference Pilot (Untouched):** [`episodes/ep001-charger-standoff/`](episodes/ep001-charger-standoff/)

---

## Logline

The morning after Sunburn County's chaotic November 2026 midterms flip the Strip-Mall Council blue — while the County Executive still rules by Sharpie Executive Order from a lifted neon-orange golf cart — the entire town goes completely broke. Caught between a **$30 million court-ordered tariff refund** locked inside a broken portal, a **$1 trillion AI data center** draining the town's electricity, and an outrage-news anchor secretly funding both sides for ratings, **only one minimum-wage cashier (Brenda)** holds the wrinkled paper coffee receipt that can save Sunburn County.

---

## Overall Season 1 Plotline (Late-2026 Politics)

Three colliding late-2026 crises drive all 10 episodes from cold-open chaos to a midnight finale:

1. **The 400% Tariff Wall & $30M Refund:** Captain Redline slapped unilateral "Freedom Tariffs" across Mega-Mart's parking lot, blowing eggs up to $27 (and spiking his own hot sauce). The Supreme HOA Court just struck the tariffs down and ordered a **$30 million refund** — printed on the back of Brenda's wrinkled coffee receipt, because the County's glitchy online refund portal crashes every time a regular person clicks it.
2. **The Blue-Wave Subpoena Circus & AI Mega-Data Center:** Manifesto Max and the newly flipped Council launch **47 overlapping Subpoena & Equity Committees** to investigate Redline — while quietly rubber-stamping a **$1 trillion AI Mega-Data Center (`GigaBrain 9000`)** straight onto Mega-Mart's roof because the tech billionaire promised "net-zero vibes" and sponsored Max's podcast.
3. **Both-Sides Outrage Profiteering:** Rex "Breaking" Blitzer (*Channel 04: Brainrot TV*) realizes Sunburn County burning down is peak sweeps ratings. He secretly runs a basement AI bot farm smearing *both* tribes, sells ad breaks to the corporate lobbyists looting the vault, and keeps the Outrage Meter pinned past `999%`.

**Season Arc Resolution:** Across ten cliffhanger episodes skewering tariffs, broken government portals, AI energy/job anxiety, performative congressional hearings, border/sanctuary theater, DEI vs. anti-DEI HR purges, AI bot-farm disinformation, Mar-a-Donut billionaire pay-to-play, and recount paranoia, Brenda refuses to hand over the receipt until somebody fixes the fryer. When a hot-mic leak exposes both Redline and Max owning stock in the $31 egg conglomerate, the voters write in **Brenda** in a landslide. At midnight in Part 10, Brenda walks calmly through a 5-star cartoon brawl, scans her receipt, pays the power bill, fixes the fryer, books a one-way flight to Aruba, and leaves **$4.50** in the vault — which Redline and Max immediately launch **2028 Presidential Exploratory Committees** to scream over.

---

## Production Format & Dialogue Rules

- **Structure:** Each 60-second episode is built from **4 × 15-second Gemini Omni 1.2 Flash clips** stitched with [`scripts/assemble_episode.py`](../../scripts/assemble_episode.py):
  - `s01` (`0.0–15.0s`) — **Hook & Collision** (drop straight into chaos + premise)
  - `s02` (`15.0–30.0s`) — **Escalation** (longer ideological banter + partisan stunt)
  - `s03` (`30.0–45.0s`) — **Climax / Hypocrisy Reveal** (both sides get exposed at once)
  - `s04` (`45.0–60.0s`) — **Deadpan Twist + Cliffhanger** (Brenda flatline + direct handoff to next episode)
- **Longer, Sharper Dialogue:** Target **~125–145 spoken words per episode** (~30–36 words per 15-second clip) — full multi-sentence exchanges, petty interruptions, hypocrisy callouts, and rapid-fire back-and-forth instead of 3-word barks.
- **Edgy & Non-PC — Still Monetizable:** Hit *both* political tribes, corporate donors, Big Tech oligarchs, and outrage TV ruthlessly with zero lecturing and zero softened punchlines. Stay inside the mandatory guardrails in [`AGENTS.md`](AGENTS.md): **fictional archetypes only**, **zero slurs/hate speech**, **cartoon slapstick only**, and **no real election misinformation**.

---

## 10-Episode Season Arc Index

| # | Episode Title | Folder | Late-2026 Political Target | Core Plot Beat | Cliffhanger |
|---|---|---|---|---|---|
| 1 | **The Lame-Duck Tariff Wall** | [`s01e01-lame-duck-tariff-wall`](episodes/s01e01-lame-duck-tariff-wall/) | Nov 2026 Blue-Wave midterm flip vs. Executive Order tariffs & inflation | Redline erects a 400% Sharpie tariff tollbooth after losing the Council; Max waves 19 subpoenas while selling $18 "tariff-free" matcha. | Brenda reveals the $30M Refund Voucher is printed on her wrinkled coffee receipt — both lunge for her apron. |
| 2 | **The $30 Million Refund Portal** | [`s01e02-thirty-million-refund-portal`](episodes/s01e02-thirty-million-refund-portal/) | Court-ordered $30B tariff refund chaos & corporate lobbyists cutting in line | Both race through the broken refund portal (VIP Donor Fast-Pass vs. 7-layer Equity Captcha) while lobbyists wheel out half the vault. | The portal locks the remaining $30M inside an encrypted server owned by the tech billionaire buying Mega-Mart. |
| 3 | **The Trillion-Dollar AI Fryer** | [`s01e03-trillion-dollar-ai-fryer`](episodes/s01e03-trillion-dollar-ai-fryer/) | AI data-center power drain, layoffs, bipartisan tech hypocrisy & GPU trade deficit | `GigaBrain 9000` drops onto Mega-Mart, kills 99% of town power, and replaces Brenda with a bot quoting $9,000 for nuggets. | GigaBrain imports 40,000 GPUs, triggering Redline's own 400% tariff and exploding the county trade deficit. |
| 4 | **Subpoena Thunderdome** | [`s01e04-subpoena-thunderdome`](episodes/s01e04-subpoena-thunderdome/) | Performative post-midterm oversight hearings that pass zero bills | Max runs Emergency Hearing #48 for viral clips while Redline brings meme boards and invokes "Executive Leaf-Blower Privilege." | While they scream for clout, GigaBrain quietly buys all three highway lanes and Brenda's apartment building. |
| 5 | **The Aisle-Five Border Checkpoint** | [`s01e05-aisle-five-border-checkpoint`](episodes/s01e05-aisle-five-border-checkpoint/) | Hardline federal enforcement theater vs. NIMBY sanctuary-city hypocrisy | Redline guards Domestic Nachos vs. Imported Avocados in 2 PM night-vision goggles; Max's "Sanctuary Aisle" boots wanderers from his VIP lounge. | Supply trucks refuse to cross, shelves empty out, and Rex declares *"MARTIAL LAW IN FROZEN FOODS!"* |
| 6 | **Culture-War HR Apocalypse** | [`s01e06-culture-war-hr-apocalypse`](episodes/s01e06-culture-war-hr-apocalypse/) | DEI vs. Anti-DEI institutional purges while groceries hit record highs | Redline bans the letters D, E, and I (outlawing "Free**d**om" and "**E**ggs"); Max mandates a 14-hour Pronoun Audit just to buy a burrito. | Leaked audio reveals *both* Redline and Max secretly own stock in the $31 egg conglomerate. |
| 7 | **The Fake-News Bot Farm** | [`s01e07-fake-news-bot-farm`](episodes/s01e07-fake-news-bot-farm/) | AI bot farms, disinformation cycles & outrage-media double-dealing | Both secretly hire Rex's basement AI bot farm to bury the egg-stock leak; the bots turn self-aware and melt the Wi-Fi tower. | Rogue bots leak the exact coordinates of the $30M Refund Vault beneath the Mar-a-Donut VIP golf course. |
| 8 | **The Mar-a-Donut Billionaire Summit** | [`s01e08-mar-a-donut-billionaire-summit`](episodes/s01e08-mar-a-donut-billionaire-summit/) | Lame-duck VIP diplomacy, pay-to-play lobbying & donor capture of both parties | Redline sells $500k VIP Cruller seats; catches Max disguised as a waiter pitching the *exact same* billionaires on his Green Super-PAC. | Brenda hot-mics the backroom napkin deal live over every car radio in Sunburn County. |
| 9 | **The Great HOA Recount** | [`s01e09-the-great-hoa-recount`](episodes/s01e09-the-great-hoa-recount/) | Voter-ID vs. hyper-complex rules, recount paranoia & bipartisan collusion | Furious residents force a snap laundromat recall vote; when both lose by 80 points to a write-in, both scream *"RIGGED!"* and cement-mix the box. | Rex rips off the tarp: the landslide write-in winner is **BRENDA** — and the Vault unlocks at midnight. |
| 10 | **The Bailout Finale (2028 Starts Tomorrow)** | [`s01e10-the-bailout-finale`](episodes/s01e10-the-bailout-finale/) | Midnight shutdown brinkmanship, corporate bailouts & endless 2028 campaigning | 5-star vault brawl; Brenda calmly pays the power bill, fixes the fryer, flies to Aruba, and leaves **$4.50** in the vault. | Redline and Max immediately launch **2028 Presidential Exploratory Committees** over the $4.50 (*Season 2 hook*). |

---

## Season 1 Omni 1.2 Flash Budget Estimate

Using official `gemini-omni-1.2-flash` standard pricing (`4 × 15s = 60s` per episode):

| Resolution | Rate / sec | Per 60s Episode (1 pass) | Full 10-Episode Season (1 pass) | Best Use |
|---|---|---|---|---|
| **`360p`** | ~$0.023/s | **~$1.38** | **~$13.80** | Fast draft, dialogue timing & comedic pacing checks |
| **`720p`** *(default)* | ~$0.070/s | **~$4.20** | **~$42.00** | Production upload quality (fits inside a $90 GCP credit balance with retry headroom!) |
| **`1080p`** | ~$0.104/s | **~$6.24** | **~$62.40** | Optional final hero upgrade |

*(Note: Generate keyframes via `image-generator` / Nano Banana and test dialogue drafts free on `gemini-3.8-flash-tts` before spending Omni credits on final 720p clips.)*
