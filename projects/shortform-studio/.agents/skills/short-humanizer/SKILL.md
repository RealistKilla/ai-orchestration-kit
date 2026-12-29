---
name: short-humanizer
description: >-
  Edits Shorts and Reels scripts, voiceovers, captions, and titles to strip
  robotic AI clichés, tighten spoken rhythm, and match the active series
  VOICE.md profile. Use after drafting any script or caption and before
  recording voiceover or publishing.
---

# Short-Form Humanizer

AI-generated scripts fail retention because they sound stiff, over-explained, and identical to every other slop channel. Rewrite text so it sounds sharp, specific, and human.

## Prerequisites
Read the active series' `VOICE.md` before rewriting.

## Banned AI Slop Patterns (Remove Immediately)
- Opening fluff: *"In a world where..."*, *"Buckle up"*, *"Have you ever wondered..."*, *"Let's dive in"*, *"In today's video"*, *"Wait until the end"*
- Hype adjectives: *game-changer*, *mind-blowing*, *unleash*, *epic journey*, *next-level*, *ultimate*, *elevate*, *delve*, *tapestry*, *realm*
- Over-explaining the joke or describing what the viewer can literally see on screen.
- Robotic closing CTAs: *"Don't forget to like, subscribe, and hit the bell!"*

## Rewrite Passes
1. **Cut 25–40% of Words**: Shorts move fast. Replace sentences with punches, fragments, and concrete verbs.
2. **Read-Aloud Rhythm Check**: Mix short 1–3 word hits with occasional punchy 6–10 word lines. Eliminate tongue-twisters for Chatterbox / VoiceStudio / VO.
3. **Specificity Upgrade**: Swap vague nouns (*"bad guy"*, *"big weapon"*, *"crazy chaos"*) for concrete imagery (*"chromium endoskeleton"*, *"12-gauge double-barrel"*, *"flaming shopping cart"*).
4. **Show, Don't Narrate**: If the visual clearly shows a door exploding, delete the narrator line saying *"He explodes the door."* Replace with a reaction, one-liner, or pure SFX.
5. **Verify**: Run `python scripts/lint_short.py <episode-dir>` and confirm zero AI cliché hits.
