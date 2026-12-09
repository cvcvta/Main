# Persona OS: Ad Studio (engineering handoff)

**Goal:** put Ethan's ad-making workflow on the Persona OS website. A customer pastes a script or a short brief,
picks a format, approves the cast, and gets a finished, voiced, captioned vertical ad. They can leave
time-stamped notes, and only the affected shot is regenerated.

The reference product is edytr.ai ("script in, finished ad out", about 45 minutes per ad). We build our own
version on our own stack and brand. Copy their flow, not their copy or assets.

## What's in this folder

| File | What it is | Who reads it |
| --- | --- | --- |
| `KIE.md` | **How it runs on Kie**: which Kie model does each step, prompt directions per call, every input the website must collect (all formats + per format), routing per format, costs | Website engineer (read right after SPEC) |
| `kie/` | TypeScript Kie client (`client.ts`), one file with every model name and request builder (`models.ts`), tests | Backend |
| `SPEC.md` | Product and system spec: user flow, screens, pipeline, data model, API, jobs, costs, milestones, acceptance criteria | Website engineer (start here) |
| `formats/formats.json` | Machine-readable registry of the 12 launch formats: pipeline type, cast rules, style lock, durations, models, QA rules | Backend. Load at boot; drives the format picker and the pipeline. |
| `formats/FORMATS.md` | Human-readable version of the registry, with the creative rules for each format | Engineer + Ethan (creative review) |
| `prompts/*.md` | System prompts for each pipeline stage (brief → script → cast → storyboard → shot prompts → QA → revise) | Backend (Claude API calls) |
| `workflows/drama-kie.md` + `drama-walkthrough.html` | **Drama on Kie, end to end**: Higgsfield's Short Drama method rebuilt for Kie, with every prompt and request for one example ad | Engineer + Ethan |
| `workflows/*.md` | **Step-by-step per format**: the filled-in prompt at every step for one example product, what to check, common failures and fixes | Ethan (testing) + engineer |
| `schemas/pipeline.schema.json` | JSON Schemas for every stage's output. Claude must return JSON that validates against these. | Backend |

**Engine: Kie.** All images, video, voice, music and transcription run through Kie (see `KIE.md`). The
`seedance25/` client at the repo root targets Higgsfield and is no longer the main route.

## The 12 launch formats

| # | Format | Tagline | Pipeline type |
| --- | --- | --- | --- |
| 1 | Drama | A scene with real stakes | `dialogue` |
| 2 | Singing ad | Your pitch as a story song | `song` |
| 3 | Pixar story | Stylised 3D, big feelings | `dialogue` |
| 4 | Episode | A show, not an ad | `dialogue` |
| 5 | AI UGC | One creator, phone-shot | `ugc` |
| 6 | Baby drama | Adult story, toddler cast | `dialogue` |
| 7 | Claymation | Hand-made clay world | `voiceover` |
| 8 | Whiteboard | Marker explainer | `voiceover` |
| 9 | Rubber hose | 1930s cartoon | `voiceover` |
| 10 | Storybook | History, explained simply | `voiceover` |
| 11 | Game cutscene | Your product, in-game | `dialogue` |
| 12 | Podcast | Two mics, one pitch | `dialogue` |

"Pixar story" is our internal label. Use a neutral public name (for example "3D Story") in the UI, and do not
put Pixar or Disney trademarks or characters in prompts or marketing.

## How to use this handoff

1. Read `SPEC.md` top to bottom. Section 11 (milestones) is the build order.
2. Build M1 end to end with **one** format (AI UGC is the simplest), then add the others. The registry is
   designed so a new format is mostly a JSON entry plus a style block.
3. The prompts in `prompts/` are v1 drafts. Ethan owns their quality. Each format also maps to one of Ethan's
   existing Claude skills (see `formats/FORMATS.md` → "Source skill"). Ask him to export those `SKILL.md`
   files into `prompts/formats/<slug>.md`; they hold the tested house rules and should override the drafts here.
