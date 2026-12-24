# UI Motion Explainer: a playbook for any brand

This is the system behind the Puzzle Piece "My Story Time" ads. It is written so the same kind of film can be made for any app or brand: a warm, voice-led motion-graphics explainer where a parent (or other narrator) tells a real story, and the product's **real UI** appears on floating phones and is "used" on screen in sync with the voice.

Swap the brand inputs listed in section 9 and keep everything else.

---

## 1. What it is, in one paragraph

A 9:16, 30 fps, voice-led film (about 60 to 125 s) in a soft, editorial, storybook look. Big serif headlines build word by word, exactly on the narrator's words. Real app screenshots sit on tilted phones with soft shadows. Small overlays (a tap ripple, typing with a caret, a check snapping on, a photo flying into a slot) make the UI feel used, not just shown. A brand-shaped object (for Puzzle Piece, the puzzle piece) carries the story's metaphors from scene to scene. The film ends on a short, quiet end card: logo mark crash-in, wordmark, one pill CTA.

---

## 2. The story shape (beat sheet)

Every film follows the same nine beats. Each beat earns one belief. Times are for a ~110 s cut; scale them to the VO.

| # | Beat | What the viewer comes to believe | Typical length | What's on screen |
|---|------|------------------|---------|-----------------|
| 1 | **Hook: the failed attempt** | "I tried everything, it didn't work." | 6–12 s | Stacked lines ("I told him. / I showed him. / I let him listen."), and brand shapes that try to fit a slot and get bounced out |
| 2 | **The moment it broke** | "Here's the exact moment." | 4–6 s | One sharp headline pair ("The nurse called his name. / He wouldn't get up."), and the group of shapes leaves while the hero's shape stays |
| 3 | **Why it's hard** | "For them, it's not small, it's overwhelming." | 6–9 s | The scene goes dark and warm, the hero shape jitters, sensory words float around it, and a negated phrase gets struck through ("It's not a ~~checkup~~.") |
| 4 | **The insight** | "Telling isn't showing." | 3–4 s | A blurred full-bleed story picture, with a small lens drifting over it to show a sharp sliver |
| 5 | **The method + proof** | "There's a proven approach." | 10–20 s | A definition headline, citation cards with a highlighter sweep and stamp, and a simple chart that draws (labeled as a schematic) |
| 6 | **The obstacle** | "But I can't do it myself." | 3–4 s | Blank cards, and the path breaks |
| 7 | **The reveal** | "Then I found [brand]." | 3–5 s | The logo mark crashes in from oversize, the wordmark rises, a glow burst |
| 8 | **Feature tour** (the bulk) | "It's this easy, and this personal." | 40–60 s | One feature per voice sentence: a headline plus a phone with the real screen plus an interaction overlay |
| 9 | **Outcome → CTA** | "It worked. I can do this too." | 10–14 s | The full-bleed story picture with the payoff line, a reassurance line, then the end card |

Rules that made it work:
- **Don't take the VO literally.** "I can't draw" became blank cards, not a stick figure. Find a visual metaphor in the brand's own shape.
- **Proof is real.** Cite sources on screen in small type. Label schematic charts as schematics. No invented numbers.
- **The feature tour is the longest part.** Give each feature its own headline and its own screen.

---

## 3. The look

### Ground
- Warm radial background, never a flat swatch: `radial-gradient(circle at 50% 28%, #fdf4d6, #f5efdf 55%, #eee7d4)`.
- A faint pattern of the brand's shape (puzzle-piece outlines) at about 55% opacity, oversized and cropped.
- Film grain over everything: fractal noise, `mix-blend-mode: multiply`, 7% opacity. For faster renders, add the grain in post with ffmpeg `noise=c0s=5:c0f=t+u`.
- Soft blurred "blobs" (big circles, 70 px blur) for local light behind the hero object.
- Mood scenes may change the ground: dark-amber overwhelm, a navy night sky with twinkling stars, a full-bleed illustration.

### Type
- **Headlines:** a display serif at weight 800 (Fraunces), tight tracking (-0.025em), line-height 1.06, dark ink (`#22362f`). Size 80–160 px on a 1080 px-wide frame.
- **Accent words:** italic, with a marker highlight behind them: `linear-gradient(transparent 55%, #f2d77d 55%, #f2d77d 90%, transparent 90%)`. Use one or two per headline, on the word that carries the meaning.
- **Supporting lines:** sans (Inter) at 500, muted (`#6c786f`), 38–52 px, set above or below the headline ("His therapist suggested").
- Headlines that sit above UI must stay on **one line** (`white-space: nowrap` and a smaller size), or they collide with the UI below.

### Color logic
- **Ink:** deep green `#22362f`.
- **Primary buttons / CTA pill:** `#21433c` with white text.
- **Accent (one meaning: "this is the point"):** warm yellow `#eec86b` / `#f2d77d`, used for markers, the active step pill, rings, dots and sparkles.
- **Warning / negation:** coral (`#c9542f`) or amber, used sparingly.

### Phones (real UI)
- Use **real app screenshots only**, with the status bar cropped off (the top ~200 px of an iPhone capture).
- Phone frame: `border-radius: 48px`, background `#fefcf7`, and a two-layer shadow `0 40px 80px rgba(40,50,35,.24), 0 6px 14px rgba(40,50,35,.1)`.
- Sizes: 500–600 px wide on a 1080 frame. Tilt them -10° to +10° on entry and let them settle to ±2–4°.
- Two-phone compositions (left phone, then the right phone pops in), or a **horizontal strip** of phones that whips sideways step by step, with a step pill above (1 Cast → 2 Style → 3 Theme) that slides to the active step.

### The brand carrier
A recurring object built from the logo's shape. It's the hero's container (the hero character's face inside a puzzle piece) and the metaphor engine:
- pieces that don't fit a slot (failed attempts),
- a board where every piece leaves except one (being left behind),
- a ring of pieces orbiting the hero (support),
- the logo mark crashing in (the reveal).

For another brand, find the equivalent: the logo shape, the core control, the product's key object.

---

## 4. Motion rules (the numbers)

All motion is keyframed against the voice's word timestamps (section 6). At 30 fps:

| Move | Duration | Ease | Notes |
|---|---|---|---|
| Headline word in | 12 f | soft land (fast start, long tail) | Rises 40–50 px. Each word appears 1–2 frames **before** it is heard |
| Punch line | 12–14 f | shrink | Words scale down into place from ~1.3–1.4×. Keep it below 1.5× or it fills the screen |
| Phone / card entry | 16–18 f | soft land | From 400–700 px below, scale 0.9 → 1, rotation settling |
| Pop (chips, avatars, icons) | 10–14 f | snap settle | Scale 0.2–0.6 → 1, opacity on over 4 f |
| Exit | 6–10 f | accelerate out | Up 30–60 px while fading. Exits are faster than entries |
| Strip whip between screens | 14 f | whip | The outgoing phone dims to 55% |
| Logo crash-in | 16 f | soft land | From 3.2× scale and -80° rotation |
| Tap (finger dot) | 3 f press, 5 f release | | A white dot squashes to 0.78×, then a ring ripples out to 2.1× over 12 f. The target reacts a frame later |
| Typing | per-character, irregular | | Only inside the product's own input fields, with a blinking caret |

Rules:
- **Nothing sits still for more than about 1.5 s.** Every scene has a slow camera push (scale 1.00 → 1.03–1.08 across the scene), and held objects float (±10–18 px bob) or tilt slightly. A held screen gets an interaction: a tap, typing, a check, a chip landing.
- **Cut on motion, never on rest.** A scene starts already moving.
- **Almost nothing fades between scenes.** Things arrive by moving, popping, unmasking or whipping.
- **One spring per film at most.** No bouncy overshoot elsewhere.
- **Spend scale once.** The big moments are the logo crash-in and one punch line. The ending gets smaller and quieter.
- The end card holds **0.6–1.4 s**, and the last shot is under a quarter of the film.

---

## 5. Making the UI feel used (overlay kit)

Draw these on top of the real screenshot, positioned in the screenshot's own pixel coordinates (scale = phone width / screenshot width):

- **Tap dot + ripple:** moves along a path, presses on the beat word.
- **Highlight ring:** a 6 px yellow border on a tile ("asking for help"), snapping from 1.15× to 1×.
- **Field focus box:** a white box with a 2 px green border over the input, plus typed text ("Dad", "Mom").
- **Choice result:** a dropdown value or chip appearing in the field ("Pet", "Teacher").
- **Check marks:** a dark green circle with a white check popping onto "+" buttons.
- **Photo upload:** a polaroid flies from off screen into the photo slot, a white flash hits, and the slot fills with the photo.
- **Avatars appear** beside the phone as each person is added (circle crop, name label, a badge for pets).
- **Floating chips** ("His class", "His teacher") land on the phone when the voice names them.
- **Speech bubble** with "Talking with the story buddy…" and typed transcript text for voice input.
- **Reader screen:** a slow pan across the page picture, words highlighting in yellow in sync with the voice (karaoke), and a "My voice" pill with an animated waveform.
- **Library / home:** a rebuilt Home screen (logo, search, characters row, filters, story cards), a heart that pops, and a replay icon that spins on "again and again".

Never invent UI. If a feature in the script isn't in the current app, flag it before animating it.

---

## 6. Sync to the voice

1. **Write the script** in the narrator's voice: short sentences, about 2.5–3 words/s, one idea per sentence.
2. **Generate the VO** (we used ElevenLabs, voice "Linda – Gentle Mom Storytime", model eleven_v4). Make two takes and pick one.
3. **Transcribe it with word timestamps** (ElevenLabs Scribe). Every on-screen word, cut and interaction is keyed to these times.
4. Pad the VO with a **0.4 s lead**. Frame = round((voice time + 0.4) × 30).
5. **Scene cuts land on sentence boundaries**, in the pause between sentences.
6. If it feels rushed, **insert pauses (0.25–0.9 s) into the VO** at natural breaks, more of them in the feature tour, and shift the animation with the same map. Never cut inside a phrase.
7. **Variants reuse the animation.** When a new VO shares most of its words with an old one (a new topic, a new CTA), align the two transcripts word by word and build a time map. The whole film re-times automatically, and only the topic-specific beats are rewritten.

---

## 7. Production pipeline

1. **Brief:** fill in the template in section 10.
2. **Script → VO → transcript** (section 6).
3. **Collect the real UI:** screen-record the app, or extract screenshots from a feature guide PDF. Crop the status bars and note each screen's key coordinates (fields, buttons, tiles).
4. **Character and story art:** lock the hero character from one reference image, then generate story illustrations with that reference plus a style reference (we used Nano Banana 2 on Higgsfield, 16:9 at 2k). Make two options each and pick one.
5. **Build** the film as an HTML page with a seek-safe timeline (GSAP-based Motion runtime). Every frame is a pure function of time, so any frame renders exactly.
6. **Check stills** at every beat before rendering. Look for text overlapping UI, wrapped headlines and dead frames.
7. **Render** headless Chrome to MP4 at 30 fps with the VO. Re-render only changed ranges and splice them when iterating.
8. **Quality gates:** correct length and audio present; no run of more than 3 flat frames; end-card hold 0.6–1.4 s; measure low-motion stretches and fix any over ~2 s.
9. **Formats:** a 9:16 master. For feeds, make a **4:5-safe 9:16**: the same 1080×1920 frame, with all text and UI fitted inside the centered 1080×1350 area (rows 285–1635), and backgrounds and full-bleed art still filling the frame.

---

## 8. Common mistakes (all happened, all fixed)

- Headlines wrapping into the step pills → keep UI-adjacent headlines on one line.
- Screens held while the VO keeps talking → add a tap, typing, a chip or a pan to every hold.
- Literal illustrations of the script → use the brand-shape metaphor instead.
- An inconsistent hero character → one reference image, used in every generation.
- A punch line scaled too big → the shrink-in mush filled the screen; cap it at 1.25–1.4×.
- A science claim stated stronger than the source → say "in one study", cite it, label the chart.
- Old UI in a new cut → re-capture the screens and re-map overlay coordinates when the app changes.
- Files over 100 MB won't push to GitHub → keep a ~5 Mbps copy for the repo.

---

## 9. What to swap per brand

| Slot | Puzzle Piece value | What to supply for a new brand |
|---|---|---|
| Ground colors | cream radial `#fdf4d6 → #eee7d4` | The brand's light ground (or a dark one if the brand is dark) |
| Ink / button | `#22362f` / `#21433c` | The brand's primary dark |
| Accent (one meaning) | yellow `#eec86b`, `#f2d77d` | One accent from the brand's palette or imagery |
| Display font | Fraunces 800 + italic | The brand's headline face (or a characterful serif or sans) |
| Body font | Inter | The brand's UI font |
| Carrier shape | puzzle piece | The logo shape or the core product object |
| Pattern | puzzle outlines | Outlines of the carrier shape |
| Logo assets | mark + wordmark | Mark (SVG/PNG) + wordmark |
| Real UI | 20 screens from the feature guide | Screenshots of the flow being shown, plus field and button coordinates |
| Hero character | Ryan (blonde, camo hoodie) | The narrator's subject, locked from one reference |
| Story art | fire drill / doctor / babysitter scenes | 1 hero illustration per story topic, same style |
| Voice | Linda (warm mom) | A voice that matches the narrator |
| CTA | "Sign up today and get a free tablet" | The offer, in one short line |

---

## 10. Brief template (fill this in)

```
BRAND
  Name / product:
  Logo files (mark, wordmark):
  Colors (ground, ink, button, one accent):
  Fonts (headline, UI):
  Carrier shape / key object:

STORY
  Narrator (who is speaking):
  Hero (who it's about) + reference image:
  The moment that went wrong (one specific scene):
  Why it's hard for them (3 sensory or emotional details):
  The insight line ("X isn't Y"):
  Proof (sources, real numbers only):
  The obstacle ("Great idea. Except..."):
  Outcome line (what happened next time):
  Reassurance line:
  CTA (one line) + end-card offer:

PRODUCT
  Features to show, in order (one per sentence):
    1. feature — screen file — the interaction to animate
    2. ...
  Screens (screenshots, status bar cropped) + key coordinates:
  Anything in the script that's NOT in the current app:

FORMAT
  Length target:
  Deliverables: 9:16 master / 4:5-safe 9:16 / variants (topics, CTAs)
  Voice: (name/style), takes to generate:
```

---

## 11. One-paragraph prompt version

> Make a 9:16, 30 fps, voice-led motion-graphics explainer for **[BRAND]** in a warm editorial storybook style. Use a soft radial **[GROUND]** background with a faint pattern of the brand's **[CARRIER SHAPE]** and light film grain. Build headlines word by word in **[DISPLAY SERIF]** 800, in **[INK]**, synced to the voiceover's word timestamps, with one or two italic accent words on a **[ACCENT]** marker highlight. Follow the beat sheet: failed attempts → the moment it broke → why it's overwhelming → insight → proven method with real cited proof → "except I can't" → logo reveal → feature tour → outcome → CTA. Show **real app screenshots** on tilted, soft-shadowed phones that land from below, and make the UI feel used with tap ripples, typing with a caret, checks, chips and photos flying into slots, each landing on the word that names it. Use the **[CARRIER SHAPE]** as the recurring metaphor object holding the hero character. Keep every frame alive (slow camera push, floating objects, no hold over ~1.5 s), cut on sentence breaks, and end on a quiet end card: logo mark crash-in, wordmark, one **[BUTTON COLOR]** pill CTA "**[CTA]**", held about 1 s.
