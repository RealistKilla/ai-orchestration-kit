# Script — epXXX-slug

- **Title:** Season X, Part X — **Episode Title**
- **Target Duration:** 60s (**8 × 6–10s** One-Shot Sitcom Formula on Gemini Omni 1.2 Flash at **720p**)
- **Synopsis Source:** [`brief.md`](brief.md)
- **Stage:** draft
- **Continuity Handoff:** (How this episode picks up directly from the final frame/fact of the previous episode.)
- **Equal-Opportunity & Monetization Check:** [ ] Fictional tropes only  [ ] Both sides roasted equally  [ ] Logic check passed  [ ] No slurs/hate speech  [ ] Cartoon slapstick only  [ ] No election misinfo

---

## Episode Setting & Spatial Map

Describe the exact room or location, time of day, lighting palette, and where every character, counter, prop, doorway, and background wall sits relative to one another. State which way each camera setup faces so shot/reverse-shot eyelines match cleanly.

- **Setup A (`setup_a_<name>.jpg`):** (Who, angle, facing direction, single hero text prop if any.)
- **Setup B (`setup_b_<name>.jpg`):** (Who, angle, facing direction, single hero text prop if any.)
- **Setup C (`setup_c_<name>.jpg`):** (Counter-angle matching Setup B's eyeline.)

---

## Verbose Scene-by-Scene Screenplay

### Scene 1 (`s01`, `0.0–7.0s` — `7s`) | Setup A (`setup_a_<name>.jpg`)

- **Camera & Framing:** Locked medium shot. List what IS inside the 9:16 safe zone and what is strictly NOT visible.
- **Prop & Hand Lock:**
  - **Right hand:** (Exact object — never swap or drop unless scripted.)
  - **Left hand:** (Exact object — never ask an occupied hand to touch a third object!)
  - **Do not spawn:** (Extra arms, extra objects, background text, unseen trigger objects.)

Write the opening environment, character posture, facial expression, and physical beat leading into the line. Establish the hook immediately inside 0–3 seconds.

> **CHARACTER:** "Exact spoken line in natural lowercase my/me casing."

Describe the exact reaction after the line finishes, what stays still, the hold beat before the cut, and why the viewer is motivated to cut straight to Scene 2.

- **Audio & SFX (Off-Screen Safe):** (Keep unseen physical object nouns out of visual I2V prompts; mark post-only SFX clearly.)
- **Pacing Check:** `X` spoken words in `7.0s` (`Y.Y words/sec` — target `<= 2.1 words/sec`).

---

*(Repeat full scene block for Scenes 2–8, ending cleanly on a deadpan beat or cliffhanger.)*

---

## Production Index

| Scene | Time | Dur | Setup | Words | Words/sec | Cut Motivation |
|---|---|---|---|---|---|---|
| `s01` | 0.0–7.0s | 7s | Setup A | 0 | 0.0 | ... |

## Lint & Humanizer Check
- [ ] Passed `short-humanizer`
- [ ] Passed `gtasatire-episode-writer` safety & logic checklist
- [ ] Passed `python scripts/lint_short.py <this-episode-dir>` (`Result: CLEAN`)
