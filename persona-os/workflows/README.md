# Workflows: step-by-step, per format

There's one file per format. Each walks through a single ad from brief to final cut. It shows the prompt that
is actually sent at each step, filled in for the same example product, and what to check before moving on.
Use these files to test each workflow by hand (paste the prompts into Claude, Higgsfield and ElevenLabs
yourself) before the engineer automates it. If a step's output fails its check, fix the prompt here first.

| File | Format | Pipeline |
| --- | --- | --- |
| `drama.md` | Drama | dialogue |
| `singing.md` | Singing ad | song |
| `story3d.md` | 3D Story (Pixar story) | dialogue |
| `episode.md` | Episode | dialogue |
| `ugc.md` | AI UGC | ugc |
| `babydrama.md` | Baby drama | dialogue |
| `clay.md` | Claymation | voiceover |
| `whiteboard.md` | Whiteboard | voiceover |
| `rubberhose.md` | Rubber hose | voiceover |
| `storybook.md` | Storybook | voiceover |
| `gamecut.md` | Game cutscene | dialogue |
| `podcast.md` | Podcast | dialogue |

## The example product (used in every file)

```
Brand:    Brightside
Product:  Brightside Cold Brew Concentrate
Package:  32 oz amber glass bottle, matte black label, white serif text
On-pack:  "BRIGHTSIDE" / "COLD BREW CONCENTRATE" / "32 FL OZ"
Promise:  Café-strength iced coffee at home in 10 seconds, about $0.60 a cup
Offer:    20% off your first order
CTA:      "Get it at brightside.co"
Photo:    product.jpg (customer upload, bottle on white)
```

## Running these on Kie (read first)

The step 7 prompts in each format file were written for a single Seedance call that carries every reference
(`@image1`, `@audio1`). On Kie, every shot is **two calls** (see `../KIE.md` section 3). Convert each step 7
prompt like this:

| Part of the step 7 prompt | Goes to | Kie call |
| --- | --- | --- |
| Style lock + "@imageN is …" lines + "First frame: …" | **Start frame prompt** ("Image 1 is …", same order as `image_input`) | `nano-banana-pro` |
| Timed action, performance, camera, audio, locks | **Video prompt** (no face descriptions, no `@` tags) | lip-sync model if the shot has a spoken or sung line (`audio_url` = the line), else image-to-video |

Approval gates on Kie: **cast** → **storyboard frames** (all start frames, before any video) → final cut.
The inputs each format needs from the user are listed in `../KIE.md` section 5.

## The 10 steps every format runs

Every format runs these steps in this order. The format files only spell out what changes.

| # | Step | Service | Output | Gate |
| --- | --- | --- | --- | --- |
| 1 | Brief analysis | Claude (Haiku) | `BriefAnalysis` JSON | — |
| 2 | Script | Claude (Opus) | `Script` JSON | user may edit |
| 3 | Storyboard | Claude (Opus) | `Storyboard` JSON (shots) | — |
| 4 | Cast design | Claude (Opus) | `CastPlan` JSON (image prompts) | — |
| 5 | Cast stills | Image model (Nano Banana Pro / Seedream) | face plates → sheets → location plates → product plate | **Gate 1: user approves cast** |
| 6 | Audio first | ElevenLabs (voice design, TTS, music) | line audio / VO track / song, with word timestamps | — |
| 7 | Shot prompts | Claude (Sonnet) | `ShotPrompt[]` | — |
| 8 | Render | Seedance 2.5 ref-to-video | one clip per shot | **Gate 2: user approves shot 1**, then the rest render in parallel |
| 9 | QA | Claude (Sonnet, vision) + STT | `QAReport` per shot, up to 2 re-rolls | shots that still fail go to the user |
| 10 | Cut | ffmpeg | mixed, captioned MP4 + SRT + clean version | user review → notes → Fix |

### Step 5 order matters
1. **Face plate first** (text-only prompt). It locks the identity.
2. **Sheet second**, with the face plate attached as the reference: "Keep the exact face from the reference."
3. **Location plates**: no people in them.
4. **Product plate**, with the customer's photo attached. Quote the on-pack text verbatim.

Never generate a sheet without its face plate attached as a reference. Never let a shot prompt describe a face
in words without passing that character's plate. These two rules prevent most identity drift.

### Seedance reference syntax (step 7)
References are numbered in the order they are passed: `image_urls[0]` is `@image1`, and `audio_urls[0]` is
`@audio1`. The prompt must say what each one is. `duration` is a whole number of seconds from 4 to 30.
Keep shots between 4 and 15 seconds.

### How to test a format by hand
1. Run steps 1 to 4 in Claude with the system prompts from `../prompts/`, plus the format's notes from its file.
2. Run step 5 in Higgsfield with the exact prompts. Check the plates against step 5's checklist.
3. Generate the step 6 audio in ElevenLabs.
4. Render **only shot 1** in Seedance with the step 7 prompt. If it fails, fix the prompt before rendering the rest.
5. Render the rest, cut them together, and score against the format's "Done when" list.
6. Record what you changed in the format file. The engineer copies it into `prompts/formats/<slug>.md`.
