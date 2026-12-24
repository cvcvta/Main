---
name: ui-motion-explainer
description: Make a voice-led 9:16 motion-graphics explainer ad that shows a brand's REAL app UI being used on floating phones, with headlines built word by word in sync with a voiceover, in a warm editorial storybook style (the Puzzle Piece "My Story Time" ads). Use when someone wants a UI animation, app explainer, product demo ad, feature-tour video or story-led app ad for any brand; wants to redo one with new UI screens, a new topic or a new CTA; or wants a 4:5-feed-safe 9:16 version.
---

# UI Motion Explainer

A narrator tells one specific story. A brand-shaped object carries the metaphors. The product's real screens land on tilted phones and get *used* (taps, typing, checks, photos flying in), each on the word that names it. The film ends on a quiet end card with one CTA.

**Read `references/playbook.md` before planning.** It holds the beat sheet, the look, the motion numbers, the overlay kit, the voice-sync method, the common mistakes and the per-brand swap table. `examples/puzzle_piece_doctor_index.html` is a complete finished film (124 s) to copy patterns from: scene markup, the `key()/pop()/rise()/out()/say()` helpers, the tap-path overlay, the step-pill strip whip and the end card.

## Toolbox

Rendering uses the motionmaxxing toolbox (a seek-safe GSAP runtime, `render.mjs` and `look.py`). Fetch it if it isn't present:

```bash
SKILL_MM="$PWD/motionmaxxing"
[ -f "$SKILL_MM/scripts/render.mjs" ] || { git clone https://github.com/Tejashmakwana/motionmaxxing.git "$SKILL_MM" && git -C "$SKILL_MM" checkout -q 8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c; }
```

In a root or cloud sandbox, point `CHROME_PATH` at a wrapper that runs Chromium with `--no-sandbox`.

This skill's own scripts, in `scripts/`:

| script | does |
|---|---|
| `timemap.py old_words.json new_words.json out.json [--anchors manual.json]` | Aligns two word-timestamp transcripts and writes a monotonic time map, so an existing film re-times to a new voiceover (new topic, new CTA, new take) |
| `vo_gaps.py in.wav out.wav gaps.json` | Inserts silences at natural breaks (`[[voice_time, seconds], ...]`) and prints the matching JS map for the film |
| `held_frames.py film.mp4` | Lists stretches where the picture barely moves (over 2 s), so each can get an interaction or camera move |
| `to_safe45.py in.html out.html [top]` | Keeps 1080×1920 but fits all text and UI inside the centred 4:5 area; backgrounds and full-bleed art still fill the frame |

## Workflow

1. **Brief.** Fill the template in `references/playbook.md` §10 with the person. Ask only for what's missing: the brand (logo, colors, fonts), the story moment, the features to show and the CTA. Then pick the brand's carrier shape yourself and say which.
2. **Script.** Follow the nine-beat shape (playbook §2), about 2.5–3 words/s, with one feature per sentence in the tour. Proof must be real and cited. Flag any feature in the script that isn't in the current app.
3. **Voiceover.** Generate it (ElevenLabs works well; make two takes and pick one), then transcribe it with word timestamps. Pad it with a 0.4 s lead; frame = round((t + 0.4) × 30).
4. **Real UI.** Get screenshots: a screen recording, a feature-guide PDF (`pdfimages -j`) or the person's own captures. Crop the status bar and note the pixel coordinates of every field, button and tile you'll animate.
5. **Character and story art.** Lock the hero character from one reference image. Generate story illustrations with that reference plus a style reference (16:9 for full-bleed use). These are illustrative: say so in the notes.
6. **Build** `film/index.html` from the example's patterns. Every on-screen word is keyed to the transcript. Phones land from below, overlays fire on their words, and every scene gets a slow camera push.
7. **Look** at stills for every beat before rendering. Check for headlines colliding with UI (keep those on one line), wrapped text, dead frames and the punch-line scale (≤1.4×).
8. **Render** (`render.mjs ... --audio vo.wav`). The in-page grain costs about 40% of render speed; you can hide `#grain` and add `noise=c0s=5:c0f=t+u` in ffmpeg instead. Run `look.py --expect <s> --expect-audio` and `held_frames.py`, then fix and re-render only the changed ranges (render `--from/--to`, splice with ffmpeg).
9. **Variants.** For a new topic or CTA on the same structure: generate the new VO, transcribe it, run `timemap.py` (add manual anchors for the beats whose wording changed), swap the time base in the film for the new map, and rewrite only the topic-specific scenes and copy.
10. **Deliver** the MP4, the editable HTML and a NOTE.md. The note covers what each beat buys, what is real UI and what is generated, the gate numbers, and anything the person must confirm (missing features, claims).

## Never

- Invent UI, stats, reviews or features. Use real screens only, and flag gaps.
- Hold a screen for more than about 1.5 s while the voice keeps talking.
- Illustrate the script literally. Find the brand-shape metaphor.
- Ship an end card held longer than 1.4 s, a web-footer ending, corner labels or scene counters.
