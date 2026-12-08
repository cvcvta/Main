# Formats (generated from `formats.json`)

Edit `formats.json`, then regenerate this file. The JSON is the source of truth.

| Slug | Name | Tagline | Pipeline | Lengths (s) | Cast | Source skill |
| --- | --- | --- | --- | --- | --- | --- |
| `drama` | Drama | A scene with real stakes | `dialogue` | 30, 60, 90 | 2–4 | drama-ad-machine + plot-compendium + shotcaller-v1 |
| `singing` | Singing ad | Your pitch as a story song | `song` | 30, 60 | 1–3 | song-style-ad |
| `story3d` | 3D Story | Stylised 3D, big feelings | `dialogue` | 30, 60, 90 | 1–3 | talking-object + 3d-animation |
| `episode` | Episode | A show, not an ad | `dialogue` | 60, 90 | 2–5 | drama-ad-machine + plot-compendium |
| `ugc` | AI UGC | One creator, phone-shot | `ugc` | 15, 30, 60 | 1–1 | ugc + ai-ugc-realism + seedance25-ugc-yapper |
| `babydrama` | Baby drama | Adult story, toddler cast | `dialogue` | 30, 60 | 2–4 | drama-ad-machine |
| `clay` | Claymation | Hand-made clay world | `voiceover` | 30, 60 | 1–3 | claymation |
| `whiteboard` | Whiteboard | Marker explainer | `voiceover` | 30, 60, 90 | 0–2 | vox-animation / motion-design |
| `rubberhose` | Rubber hose | 1930s cartoon | `voiceover` | 30, 60 | 1–3 | shorts-animator |
| `storybook` | Storybook | History, explained simply | `voiceover` | 30, 60, 90 | 1–4 | vox-animation + paper-animation |
| `gamecut` | Game cutscene | Your product, in-game | `dialogue` | 30, 60 | 2–3 | talking-object + shotcaller-v1 |
| `podcast` | Podcast | Two mics, one pitch | `dialogue` | 30, 60, 90 | 2–2 | seedance25-ugc-yapper + shotcaller-v1 |

## Drama (`drama`)
*A scene with real stakes* · pipeline `dialogue` · render style `photoreal`

**Script rules**

- One live-action scene or a short run of scenes with a clear conflict in the first 3 seconds
- The product solves the conflict or is the turn; it is never a commercial break
- Dialogue only, no narrator; lines short enough to say in under 6 seconds
- End on a resolution beat plus a visual product moment

**Style lock** (prepended unchanged to every image and video prompt)

> Photorealistic live-action film still, shot on a cinema camera with a 35mm lens, natural motivated light, shallow depth of field, subtle film grain, real skin texture with pores, grounded wardrobe, no beauty retouching.

**Camera:** Handheld or slow dolly, coverage of singles and over-the-shoulder, 1 wide establishing shot

**Audio:** dialogue: `tts_per_line_lipsync`, music: `light_score_optional`, sfx: `diegetic`

**Extra QA checks:** emotion on faces matches the line; eyelines consistent across reverse shots

## Singing ad (`singing`)
*Your pitch as a story song* · pipeline `song` · render style `animated_3d`

**Script rules**

- Whole ad is one original song sung in first person by the customer character
- Verse states the problem, pre-chorus the discovery, chorus names the product and the payoff
- Genre matched to the audience; lyrics rhyme and scan; product name lands on a strong beat
- 1 to 2 on-camera singing shots, everything else B-roll cut to the beat

**Style lock** (prepended unchanged to every image and video prompt)

> Stylised 3D animated feature-film look, soft global illumination, expressive oversized eyes, rounded appealing shapes, rich saturated colour, subsurface skin scattering, cinematic depth of field.

**Camera:** Music-video coverage: push-ins on the chorus, cuts on downbeats

**Audio:** dialogue: `none`, music: `generated_song_is_only_audio`, sfx: `none`

**Extra QA checks:** mouth shapes follow the sung syllables in singing shots; cuts land within 2 frames of a beat

## 3D Story (`story3d`)
Internal name: Pixar story. Use the public name in the UI.

*Stylised 3D, big feelings* · pipeline `dialogue` · render style `animated_3d`

**Script rules**

- A short animated film with a grown-up cast and an emotional arc
- Big readable emotions; a visual gag or heart moment every 8 to 10 seconds
- Product appears as a natural object in the world, rendered in the same 3D style but with its real shape and label

**Style lock** (prepended unchanged to every image and video prompt)

> Stylised 3D animated feature-film look, soft global illumination, expressive oversized eyes, rounded appealing shapes, rich saturated colour, subsurface skin scattering, cinematic depth of field. Original characters only.

**Camera:** Animated-film staging: clear silhouettes, motivated camera moves

**Audio:** dialogue: `tts_per_line_lipsync`, music: `orchestral_bed`, sfx: `cartoon_light`

**Extra QA checks:** no resemblance to existing animated characters

## Episode (`episode`)
*A show, not an ad* · pipeline `dialogue` · render style `photoreal`

**Script rules**

- A titled episode of an ongoing drama series, about 90 seconds
- Open cold on tension, title card beat at 5 to 8 seconds, end on a cliffhanger
- Product is woven into the plot, not pitched; the cliffhanger makes viewers want part 2
- Keep a series bible (characters, world) so later episodes reuse the cast

**Style lock** (prepended unchanged to every image and video prompt)

> Prestige streaming-drama look, photorealistic, moody low-key lighting, teal-and-amber grade, anamorphic lens character, fine film grain, real skin texture.

**Camera:** Slow push-ins, close-ups on reactions, one stylish establishing shot

**Audio:** dialogue: `tts_per_line_lipsync`, music: `tension_score`, sfx: `diegetic`

**Extra QA checks:** title card text exact if used

## AI UGC (`ugc`)
*One creator, phone-shot* · pipeline `ugc` · render style `photoreal_phone`

**Script rules**

- One creator talking to their own phone, first person, casual spoken language with small fillers
- Hook in the first 2 seconds, problem, discovery, proof or demo, soft CTA
- Creator holds or uses the product on camera at least twice
- Camera changes are written as the creator's actions (flips camera, props phone on the counter)

**Style lock** (prepended unchanged to every image and video prompt)

> Shot on an iPhone front camera, vertical, handheld selfie framing, slight wide-angle distortion, auto exposure, natural home lighting, real unretouched skin, everyday clothes, lived-in background.

**Camera:** Selfie arm's length, occasional prop-up on a surface, quick jump cuts

**Audio:** dialogue: `tts_per_line_lipsync_phone_eq`, music: `none`, sfx: `room_tone`

**Extra QA checks:** looks like a real phone video, not a commercial; product label readable at least once

## Baby drama (`babydrama`)
*Adult story, toddler cast* · pipeline `dialogue` · render style `photoreal`

**Script rules**

- A full adult story (workplace, relationship, business deal) played completely straight by toddlers
- Adult voices, adult vocabulary, zero winking at the camera; the comedy is the contrast
- Toddlers wear miniature adult wardrobe; sets are adult-scale or toddler-scale replicas
- Wholesome only: no romance, violence, alcohol or anything sexualised

**Style lock** (prepended unchanged to every image and video prompt)

> Photorealistic live-action, cinematic lighting, toddlers in tailored miniature adult outfits, serious expressions, shallow depth of field, real skin texture.

**Camera:** Played like a serious drama: singles, slow push-ins

**Audio:** dialogue: `tts_per_line_lipsync_adult_voices`, music: `dramatic_score`, sfx: `diegetic`

**Extra QA checks:** characters read as toddlers age 1 to 3; content is family-safe

## Claymation (`clay`)
*Hand-made clay world* · pipeline `voiceover` · render style `claymation`

**Script rules**

- Voice-over sales story told by a warm narrator over a handmade clay world
- Problem shown as a small clay disaster, product arrives as the fix
- Product is rendered as a clay version that keeps its real shape, colours and label

**Style lock** (prepended unchanged to every image and video prompt)

> Stop-motion claymation, handmade plasticine characters and sets, visible fingerprints and tool marks, slightly uneven surfaces, miniature practical lighting, shallow depth of field like a tabletop set, motion on twos.

**Camera:** Tabletop miniature camera, gentle slides and tilts

**Audio:** dialogue: `none`, vo: `narrator_track`, music: `playful_bed`, sfx: `foley_squish`

**Extra QA checks:** material reads as clay, not CG plastic

## Whiteboard (`whiteboard`)
*Marker explainer* · pipeline `voiceover` · render style `whiteboard`

**Script rules**

- Narrated explainer drawn live in marker on a whiteboard
- One idea per drawing; short headline words written by hand are allowed and must be spelled exactly
- Product drawn as a recognisable sketch, then the real product photo may pop in at the end

**Style lock** (prepended unchanged to every image and video prompt)

> Hand-drawn black and coloured marker on a clean white board, a hand holding a marker draws the lines in real time, simple confident strokes, light paper-white background, slight marker bleed.

**Camera:** Locked-off top-down or straight-on, occasional zoom to the next drawing

**Audio:** dialogue: `none`, vo: `narrator_track`, music: `light_bed`, sfx: `marker_squeak`

**Extra QA checks:** any handwritten words spelled exactly as in the storyboard

## Rubber hose (`rubberhose`)
*1930s cartoon* · pipeline `voiceover` · render style `rubberhose_2d`

**Script rules**

- A 1930s black-and-white cartoon story with an old-radio-style narrator
- Bouncy slapstick, exaggerated squash and stretch, sight gags
- Original characters only; no resemblance to any existing cartoon character

**Style lock** (prepended unchanged to every image and video prompt)

> 1930s black-and-white rubber-hose cartoon, hand-inked lines, bendy limbs without elbows, pie-cut eyes, white gloves, film scratches, gate weave, slight flicker, grainy monochrome.

**Camera:** Flat 2D staging, side-scrolling pans

**Audio:** dialogue: `none`, vo: `narrator_track_vintage_eq`, music: `ragtime_bed`, sfx: `cartoon_vintage`

**Extra QA checks:** frame stays monochrome; no resemblance to existing cartoon characters

## Storybook (`storybook`)
*History, explained simply* · pipeline `voiceover` · render style `storybook_ink`

**Script rules**

- An explain-like-I'm-five history lesson that leads to the product
- Opens with a curious question about the past, answers it with a true historical fact, bridges to the product
- Facts must be real; flag any claim the writer is not sure of

**Style lock** (prepended unchanged to every image and video prompt)

> Hand-inked sepia storybook illustration, crosshatched pen lines, aged paper texture, muted earth tones, gentle parallax motion like a turning picture book.

**Camera:** Slow parallax push-ins and pans across illustrations

**Audio:** dialogue: `none`, vo: `storyteller_track`, music: `period_bed`, sfx: `light`

**Extra QA checks:** no anachronistic objects except the product in the bridge

## Game cutscene (`gamecut`)
*Your product, in-game* · pipeline `dialogue` · render style `game_ps2`

**Script rules**

- A deadpan dialogue scene that looks like a cutscene from an early-2000s open-world console game
- Stiff delivery, dry humour, mission-briefing structure; the product is the mission item
- Original characters and world; no real game names, logos or characters

**Style lock** (prepended unchanged to every image and video prompt)

> Early-2000s console game cutscene, low-poly character models, simple textures, baked lighting, slightly stiff animation, limited facial movement, fixed cinematic camera angles, 4:3 safe framing inside the vertical frame.

**Camera:** Static cutscene angles, hard cuts between speakers

**Audio:** dialogue: `tts_per_line_lipsync_flat_delivery`, music: `game_ambient`, sfx: `game_ui_light`

**Extra QA checks:** looks like a game render, not photoreal

## Podcast (`podcast`)
*Two mics, one pitch* · pipeline `dialogue` · render style `photoreal`

**Script rules**

- A clip from a video podcast: host and guest, natural back-and-forth
- Opens mid-conversation on a bold claim; the guest tells a story where the product is the answer
- Product on the table and handled at least once; feels like a clip, not an ad

**Style lock** (prepended unchanged to every image and video prompt)

> Video podcast studio, two people at a table with broadcast microphones on boom arms, warm practical lights, dark acoustic-panel background, photorealistic, real skin texture, 3-camera podcast coverage.

**Camera:** Wide two-shot plus a single on each speaker; cut to whoever talks

**Audio:** dialogue: `tts_per_line_lipsync_studio_eq`, music: `none`, sfx: `room_tone`

**Extra QA checks:** microphones and table consistent across shots
