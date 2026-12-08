# 3D Story (internal: "Pixar story"): "Stylised 3D, big feelings"

**What it is:** a short 3D animated film with a grown-up cast and an emotional arc. It looks like a feature
animation, but every character is original.
**Pipeline:** `dialogue` (optional narrator) · **Length:** 30/60/90 s · **Shots:** 6 to 12 · **Cast:** 1 to 3
Same engine as **Drama** (`drama.md`). Only the differences are listed here.

> Never write "Pixar", "Disney" or any studio or character name in a prompt or in public copy. Use the style lock below.

---

## Step 2 Script: 3D Story block
```
3D Story rules:
- An emotional arc in miniature: LONGING → OBSTACLE → SMALL MIRACLE (the product) → JOY, with a visual gag every 8-10 s.
- Grown-up cast (office worker, retired dad, night-shift nurse). Big readable emotions and physical comedy.
- Fewer words than live action: about 60% of the runtime is action with no dialogue. Lines ≤ 10 words.
- Optional narrator for the opening line only ("Every morning, Gary had the same problem.").
```
**Example:** Gary, a night-shift nurse, sleepwalks past a café queue every morning. One morning a Brightside bottle
in his fridge glows like a sunrise; the whole kitchen comes alive.

## Step 4 to 5 Cast and stills
Style lock (prepended to every image and video prompt):
```
Stylised 3D animated feature-film look, soft global illumination, expressive oversized eyes, rounded appealing
shapes, rich saturated colour, subsurface skin scattering, cinematic depth of field. Original characters only.
```
Face plate example:
```
[style lock] Character design turnaround plate: chest-up, a 50-year-old man, round friendly face, big tired
eyes with dark circles, bushy grey moustache, balding with tufts at the sides, teal hospital scrubs.
Facing camera, neutral expression. Plain mid-grey background, flat even light.
```
Product plate: "the Brightside bottle rendered in the same 3D style, keeping its exact amber glass,
black label and the text 'BRIGHTSIDE' / 'COLD BREW CONCENTRATE'."
**Gate 1 check:** the character looks original (doesn't resemble a known film character). The product keeps its real shape and label.

## Step 6 Audio
Character voice with animated-film energy (bigger, warmer). Orchestral bed; light cartoon SFX (whooshes, sparkles).

## Step 7 Example (no dialogue, 6 s)
```
[style lock] @image1 is Gary: keep his exact design, moustache and teal scrubs. @image2 is his tiny apartment
kitchen at dawn. @image3 is the Brightside bottle: keep its exact shape and label text.
First frame: medium shot, Gary opens the fridge, the bottle inside glows warm gold.
0-2 s: golden light spills over his face, his eyes go huge. 2-4 s: he lifts the bottle like a trophy.
4-6 s: the morning sun bursts through the window behind him, the plants on the sill perk up.
Gentle push-in. Audio: soft magical chime, fridge hum, no speech, no music.
```
**Common failures:** the 3D look drifts photoreal (repeat "stylised 3D animation, not photoreal"); the label gets cartoon-garbled (put the product plate at `@image1` for product shots).

## Done when
- [ ] consistent original characters  - [ ] arc with a heart moment  - [ ] product real shape and label  - [ ] no studio or IP names anywhere
