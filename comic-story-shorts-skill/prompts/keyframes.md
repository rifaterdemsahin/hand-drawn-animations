# Vertical `9:16` Start & End Keyframe Prompt Templates (`$0`)

Always attach **`refs/char_style_sheet.png`** as your image reference on EVERY keyframe generation (`9:16` vertical, `1080x1920`).

---

## Core Prompt Prefix (Prepend to Every Keyframe)

```text
Vertical 9:16 2D hand-drawn indie-comic illustration matching the exact character design, bold uniform black monoline ink linework, and 100% flat cel colors of the attached reference sheet. ZERO 3D shading, ZERO painterly blurs, ZERO photographic lighting. Electric signature palette: sunlit coral-pink highlights (#F48C8A) slashing diagonally across deep cobalt-indigo interior shadows (#2E56A6), warm terracotta wood (#C9785C), glowing glacier-cyan ice (#7AD2F8), luminous warm gold (#F6D03B). Subtle vintage print-dust specks in solid dark fills. Leave the lower third (y=75%-86%) uncluttered enough for bold yellow captions.
```

---

## Keyframing Rules That Prevent AI Animation Failures

1. **Same-room Start + End pairs (FLF):** When animating from `start.png` to `end.png`, keep the exact same room architecture, sunbeam angle, and character position on screen so `seedance_2_0_mini` interpolates smoothly with zero teleporting.
2. **NO cross-character whip-pans in FLF:** Never put a character on the left of `start.png` and a front close-up of that same character in `end.png` expecting a whip-pan — the video model will clone the character! Instead, animate the action shot cleanly (`I2V` or short `FLF`) and **hard-cut** to a separate reaction close-up (`I2V` from `end.png`).
3. **One clean physical displacement per beat:** Specify concrete kinematics in the animation prompt (e.g., "pulls glowing handful of golden sawdust from waistcoat pocket", "takes big sip and lowers glass as frost stars burst outward") rather than vague mood words.
4. **Prop text protection:** When a keyframe includes bold signage (`BOSTON ICE HOUSE`, `FREE ICE`, `ICE DEPOT`, `$0 COST`), make the letters large, hand-inked, high-contrast, and explicitly lock them in the animation prompt so letters never morph into floating particles.

---

## Example Beat Pair (`S01` Hook — Doorway Pullback)

- **`s01_start.png`:** Tight bust close-up of the hero merchant (teal coat, black top hat, smug smirk) inside a cobalt-blue wooden icehouse slashed by a diagonal coral-pink sunbeam, stacks of glowing glacier-cyan ice blocks behind him and iron ice tongs hanging on the timber wall.
- **`s01_end.png`:** Wide exterior pullback straight through the open double timber barn doors of the sunlit coral-pink warehouse with a bold weathered hand-lettered sign **`BOSTON ICE HOUSE`** above the doorway, snow patches on the wooden harbor dock in the foreground, and the small merchant standing proudly with hands on hips behind his ice-stacked counter inside.
