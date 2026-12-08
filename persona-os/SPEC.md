# Persona OS Ad Studio: spec v1

Owner: Ethan (product + creative) · Build: website engineer · Status: ready for build

---

## 1. What we are building

A web app inside Persona OS that turns **a script or a short brief** into a **finished vertical video ad** in one
of 12 formats. The system writes, casts, storyboards, renders, checks and edits the ad. The human makes two
decisions: approve the cast, then approve the cut (or leave notes on it).

Target: a finished 30 to 60 s ad in about 45 minutes of wall-clock time, with under 5 minutes of human time.

### Non-goals for v1
- A free-form timeline editor. Edits happen through notes and a small set of controls (captions, text, hook, ending).
- Long-form (over 3 min). The pipeline should not assume a limit, but v1 is tested on 15 to 90 s.
- Publishing to ad platforms. v1 ends at download.

---

## 2. User flow

```
Onboarding (once)       Brand ──► (optional) engine key ──► first brief
                                                 │
New ad                  Format ──► Brief/script + assets ──► Settings (length, ratio)
                                                 │
Stage A  Write          Script + storyboard generated  ──► user can edit script text (optional)
Stage B  Cast           Character + location + product sheets ──► USER APPROVES CAST  (gate 1)
Stage C  First shot     Shot 1 renders ──► user approves or notes  (gate 2, spend check)
Stage D  Render         Remaining shots render in parallel, each auto-QA'd, failed ones re-rolled
Stage E  Cut            Voice/music/SFX mix, assembly, captions ──► script word-check
Review                  Player + timeline + notes ──► Fix (re-render only noted shots) ──► Approve ──► Download
```

Rules:
- **Nothing that costs render money runs before gate 1.** Writing and stills are cheap; video is not.
- After gate 2, the full render runs inside the budget shown to the user. A step that would exceed it stops
  and asks again.
- Each stage is resumable. Closing the tab never loses work; the user gets an email/push when a gate is waiting.

### Inputs on the brief screen
| Field | Required | Notes |
| --- | --- | --- |
| Format | yes | From the 12-card grid (hover plays a sample, like the screenshot). |
| Brief **or** script | yes | Free text. If it reads as a full script (has speaker lines or scene headings), skip script writing and only structure it. |
| Product | yes | Pick from brand products (name, photos, on-pack text, URL). |
| Reference ad | no | MP4/MOV. Used for "swipe" mode later (v2); in v1 only analysed for pacing and hook. |
| Length | yes | 15 / 30 / 60 / 90 s. Format may restrict (see registry `durations`). |
| Aspect ratio | yes | 9:16 default; 4:5, 1:1, 16:9. |
| Language | no | Default English. |
| Notes for the writer | no | Tone, offer, CTA, must-say lines. |

### Brand setup (onboarding)
Brand name, website URL (we scrape it), optional brand file (PDF/DOCX/MD), products with photos.
Store a generated **brand profile**: voice, audience, offer, claims we can and cannot make, colours, logo.
Every writing prompt receives it.

---

## 3. Screens

1. **Format picker.** 12 cards in a 6×2 grid (matches the screenshot): poster frame, name, tagline,
   hover-to-play sample MP4. Click → brief screen with that format preselected.
2. **Brief.** Fields above. Shows an estimate ("about $X, about 40 min") before submit.
3. **Script.** Scenes and lines, editable inline. Button "Looks good → cast".
4. **Cast review (gate 1).** One card per character (face plate + sheet), per location, and the product plate.
   Per card: Approve · Regenerate · "Change: ___" (text note) · upload my own image. Button "Approve cast".
5. **Progress.** Per-shot tiles: queued → rendering → checking → done / re-rolling. Live via SSE or websocket.
6. **Review.** Video player; timeline strip of shots with timecodes; "Whole video / Frame by frame" toggle.
   - Notes pinned to a timestamp, optional up to 4 images ("make her smile on this line").
   - Controls that need **no re-render**: captions (style Clean/Bold/Box/Cinema, size S/M/L, position
     High/Middle/Low), hook title text overlay, stickers/logo, music volume, pronunciation fixes
     ("say it like ___", re-voices only that line for VO formats).
   - Controls that **do** re-render (show cost first): Fix notes, "New hook (keep the body)",
     "Extend the ending" (+5/8/10/12/15 s).
   - Approve → Download (MP4, plus SRT and a clean no-caption version).
7. **Library.** All ads, filter by brand/format/status, favourites.

---

## 4. Pipeline architecture

### 4.1 Components
| Component | Tech (suggested) | Role |
| --- | --- | --- |
| Web app | Next.js + our existing Persona OS auth | Screens above |
| API | Same app (route handlers) or a small service | CRUD, starts jobs, streams progress |
| Orchestrator | Durable workflow engine (Temporal, Inngest, or a Postgres-backed queue with idempotent steps) | Runs the stage graph, gates, retries, budget checks |
| Workers | Python or Node; ffmpeg installed | Call model APIs, assemble video |
| DB | Postgres | Entities in section 5 |
| Storage | S3/R2 + CDN | Every image, clip, audio file, final cut |
| LLM | Claude API | Script, cast design, storyboard, shot prompts, QA, revisions |

Use a durable workflow engine. Renders take minutes, fail randomly and get re-rolled; a plain request/response
backend will lose state.

### 4.2 Model adapters
> **Superseded for v1 by `KIE.md`:** Kie runs every image, video, TTS, music and STT call, and shots use the
> two-call route (start frame, then lip-sync or image-to-video). The adapter interface below still applies.

Put every vendor behind an interface so we can swap engines per format and per customer.

| Adapter | Interface | v1 provider | Alternatives |
| --- | --- | --- | --- |
| `LLM` | `complete(system, messages, json_schema) -> json` | Claude: `claude-opus-5-5` for script/storyboard, `claude-sonnet-5-5` for shot prompts + QA, `claude-haiku-5-5` for classification | — |
| `ImageGen` | `generate(prompt, refs[], aspect) -> url` | Higgsfield (Nano Banana Pro / Seedream) | ElevenLabs creative, Fish Audio media |
| `VideoGen` | `submit(prompt, image_refs[], audio_refs[], video_refs[], duration, aspect, resolution, generate_audio) -> job` / `poll(job)` | Seedance 2.5 ref-to-video via `seedance25/` client in this repo | Kling 3.0 Omni, Veo |
| `TTS` | `speak(text, voice_id, style) -> audio + word timestamps` | ElevenLabs | Fish Audio |
| `VoiceDesign` | `design(description) -> voice_id` | ElevenLabs voice design | Fish Audio |
| `Music` | `song(lyrics, style, duration) -> audio` / `bed(mood, duration)` | ElevenLabs Music (or Suno) | — |
| `STT` | `transcribe(audio) -> words with timestamps` | ElevenLabs Scribe or Whisper | — |
| `Vision` | used through the LLM adapter: Claude reads frames | Claude | — |

Keys: v1 uses **our** keys and bills the customer in credits. Design the adapter config so a customer key
("bring your own engine key") can be added later per account.

### 4.3 Stage graph (one ad)

```
brief ─► [A1] analyse brief ─► [A2] script ─► [A3] storyboard ─► [B1] cast design ─► [B2] cast stills
                                                                                          │
                                                                                 GATE 1: approve cast
                                                                                          │
     [C0] audio-first assets (format dependent: dialogue lines TTS, VO track, or song) ◄──┘
                       │
                  [C1] shot prompts ─► [C2] render shot 1 ─► GATE 2: approve first shot
                                                                   │
                                     [D1] render shots 2..n in parallel ─► [D2] per-shot QA ─► re-roll (max 2)
                                                                   │
                     [E1] assemble ─► [E2] mix ─► [E3] captions ─► [E4] script word-check ─► review
```

Stage details (prompts are in `prompts/`, outputs validate against `schemas/pipeline.schema.json`):

| Stage | Input | Output | Prompt |
| --- | --- | --- | --- |
| A1 Analyse | brief, brand profile, product, format | `BriefAnalysis` (is it already a script? angle, audience, offer, CTA, must-say) | `01-brief.md` |
| A2 Script | analysis + format rules + length | `Script` (scenes, beats, lines with speaker, VO/dialogue/lyric, target seconds) | `02-script.md` |
| A3 Storyboard | script + format | `Storyboard` (shots: duration 4 to 15 s, camera, action, which lines, which cast, which location) | `03-storyboard.md` |
| B1 Cast design | storyboard + format style | `CastPlan` (characters, locations, props, product plate; image prompts per asset) | `04-cast.md` |
| B2 Cast stills | CastPlan | image URLs per asset (face plate → sheet → outfit; location plates; product plate) | — |
| C0 Audio first | script + cast voices | per-line audio + word timestamps (dialogue/VO), or full song + transcript (song) | — |
| C1 Shot prompts | storyboard + approved cast + audio timings | `ShotPrompt[]` (final video prompt, refs, duration, audio refs) | `05-shot-prompts.md` |
| D2 QA | rendered clip frames + shot prompt + cast refs | `QAReport` (pass/fail per check, fix hint) | `06-qa.md` |
| Fix | user note + shot prompt | revised `ShotPrompt` | `07-revise.md` |

### 4.4 Audio strategy per pipeline type
This decides how lip-sync and timing work. Get it right first.

| Pipeline type | Formats | Audio approach |
| --- | --- | --- |
| `dialogue` | Drama, Episode, Baby drama, 3D Story, Game cutscene, Podcast | Each character gets a designed voice (TTS). Generate each line first. For on-camera lines, pass the line's audio as `audio_urls` to Seedance so the mouth syncs to our voice. Shot duration = line audio length + padding, rounded up to a whole second, min 4 s. Off-camera lines are laid over in the mix. Set `generate_audio=true` for room tone/SFX, then replace dialogue in the mix with the clean TTS line. |
| `voiceover` | Claymation, Whiteboard, Rubber hose, Storybook | Generate the whole VO track first (one voice, word timestamps). Storyboard cuts on VO phrase boundaries. Clips render silent or with SFX only (`generate_audio=true`, prompt says "no speech, no music"). Music bed under VO. |
| `song` | Singing ad | Generate the song first (lyrics + style). Transcribe for line timings. 1 to 2 lip-sync shots (song segment as `audio_urls`), the rest is B-roll cut to the beat. Song is the only audio. |
| `ugc` | AI UGC | One creator, one voice. Each beat is a selfie shot with the line's audio as `audio_urls`. Phone-mic EQ, light room noise, no music by default. |

### 4.5 Consistency rules (the hard part)
- **Lock assets before shots.** Every character has a face plate (chest-up, neutral grey background, flat light)
  and a sheet. Every shot passes the relevant plates as `image_urls`. Never describe a face in a shot prompt
  without its plate.
- **Product plate** from the customer's own photo, with on-pack text copied verbatim into the prompt.
- **Style lock block** per format (in the registry) is prepended to every image and video prompt, unchanged.
- **One location plate per set**, reused for every shot in that set.
- Seedance 2.5 accepts up to 30 image refs and 4 to 30 s duration (see `seedance25/params.py`). Keep refs
  under 6 per shot in practice; more refs → more drift.

### 4.6 QA (automatic, per shot)
Sample 6 frames per clip (start, 20/40/60/80 %, end) and send them with the cast plates and the shot prompt to
Claude (`06-qa.md`). Checks: same face as plate, correct character count, product shape and label legible and
correct, no on-screen text or watermarks unless asked, no extra limbs/fingers, style matches format, action
matches the beat. For lip-sync shots also run STT on the clip and compare with the line.
Fail → apply the fix hint to the prompt → re-roll. Max 2 automatic re-rolls per shot, then flag it for the user.

### 4.7 Assembly (ffmpeg)
1. Normalise clips (fps 24 or 30, same resolution, same SAR).
2. Trim each clip to its storyboard in/out (models often add a slow first/last second).
3. Lay audio: dialogue/VO lines at their timestamps, music bed with sidechain duck under speech (−18 dB under
   VO, −12 dB otherwise), SFX from clip audio at −6 dB under speech.
4. Loudness: −14 LUFS integrated, −1 dBTP.
5. Captions: from the script text, timed with TTS/STT word timestamps. Burn-in version + SRT + clean version.
6. Script word-check: STT on the final mix vs the script. Any missing/garbled word → re-voice that line
   (VO formats) or flag the shot (dialogue formats).

Caption, overlay, music-volume and pronunciation edits must re-run only step 3 to 6. No video re-render.

---

## 5. Data model (Postgres)

```
brand(id, org_id, name, website, profile_json, logo_url, created_at)
product(id, brand_id, name, url, description, onpack_text, photos[] , created_at)
ad(id, brand_id, product_id, format_slug, status, length_s, aspect, language,
   brief_text, writer_notes, reference_video_url, budget_cents, spent_cents,
   current_version_id, created_by, created_at)
ad_version(id, ad_id, n, script_json, storyboard_json, cast_plan_json, final_url, srt_url, clean_url,
           caption_style_json, overlays_json, approved_at, created_at)
asset(id, ad_id, kind[character|location|prop|product|voice|song|vo_track],
      key, prompt, url, status[draft|approved|rejected], meta_json, created_at)
shot(id, ad_version_id, idx, start_s, end_s, storyboard_json, prompt_json,
     status[queued|rendering|checking|done|failed|needs_user], attempt, clip_url, qa_json, cost_cents)
note(id, ad_version_id, t_s, text, image_urls[], shot_id, resolved_in_version_id, created_by, created_at)
job(id, ad_id, stage, provider, external_id, request_json, response_json, status, cost_cents, started_at, ended_at)
credit_ledger(id, org_id, ad_id, delta_cents, reason, created_at)
```

`ad.status`: `draft → writing → cast_review → first_shot_review → rendering → cutting → review → approved`
(`failed` and `canceled` from any state).

Each Fix creates a new `ad_version` that reuses every shot it does not touch.

---

## 6. API (internal, JSON)

```
POST   /api/ads                          create ad from brief → starts A1..B2
GET    /api/ads/:id                      ad + current version + shots + assets
GET    /api/ads/:id/events               SSE progress stream
PATCH  /api/ads/:id/script               edit script before cast (re-runs A3, B1)
POST   /api/ads/:id/assets/:aid/regenerate   {note?}
POST   /api/ads/:id/assets/:aid/upload       replace with user image
POST   /api/ads/:id/cast/approve         gate 1 → C0, C1, render shot 1
POST   /api/ads/:id/first-shot/approve   gate 2 → render rest
POST   /api/ads/:id/notes                {t_s, text, image_urls[]}
POST   /api/ads/:id/fix                  re-render shots with open notes → new version
POST   /api/ads/:id/hook                 new hook, keep body
POST   /api/ads/:id/extend               {seconds}
PATCH  /api/ads/:id/finish               captions/overlays/music volume/pronunciations (no re-render)
POST   /api/ads/:id/approve
GET    /api/ads/:id/download?variant=captioned|clean|srt
GET    /api/formats                      registry for the picker (from formats.json)
POST   /api/estimate                     {format, length_s, aspect, resolution} → {cents, minutes}
```

Every endpoint that spends money returns the estimate first, and requires `confirm_cents` matching it
(or under the ad's remaining budget).

---

## 7. Costs and credits

- Estimate = Σ shots × Seedance cost (use `seedance25.pricing.estimate_cost`) × (1 + expected re-roll rate,
  start at 0.35) + stills + TTS/music + LLM.
- Example: 30 s ad, 9:16, 720p, 6 shots of 5 s, no video refs:
  `ceil(30 × 720 × 1280 × 24 / 1024) = 648,000 tokens → ≈ $13.87` before re-rolls. Show the user a credit
  number, not dollars, and set margin in config.
- Record every provider call in `job` with its cost; write `credit_ledger` rows on completion, refund failed
  provider jobs.
- Free tier idea: first ad free at 480p, watermark on.

---

## 8. Safety and compliance

- No real people's likeness, no celebrities, no copyrighted characters, no brand names other than the
  customer's. Cast is generated, not uploaded faces of real people (an uploaded "my own image" must be the
  customer's own product or a person who has consented; add a checkbox).
- Claims: the script prompt receives the brand's allowed/forbidden claims. Health, finance and before/after
  claims get flagged for the user before render.
- Provider NSFW refusals: mark the shot `needs_user`, do not loop.
- Keys stay server-side. Never send provider keys to the browser.

---

## 9. Observability

- Per ad: timeline of stages with durations and costs (admin view).
- Per format: re-roll rate, QA fail reasons, average cost, approval rate on first cut. These tell Ethan which
  prompts need work.
- Store every prompt and model response (`job.request_json/response_json`). Prompt versions are tagged so we can
  compare.

---

## 10. Acceptance criteria (v1 done)

1. A user can go from format pick to downloaded MP4 for **all 12 formats** without engineer help.
2. The same character's face is recognisably the same in ≥ 90 % of shots (QA pass rate on first or second try).
3. Lip-sync formats: STT of the final cut matches the script at ≥ 97 % word accuracy.
4. A note on one shot re-renders only that shot; everything else is reused byte-for-byte.
5. Caption/overlay/music edits finish in under 60 s with no provider video call.
6. No render money is spent before cast approval. Budget overruns stop and ask.
7. Closing the browser mid-render and returning later shows the correct state.
8. P50 wall-clock from brief to first cut ≤ 45 min for a 30 s ad.

---

## 11. Milestones (build order)

| M | Scope | Proves |
| --- | --- | --- |
| M1 | Brand + product setup, format picker, brief → script → storyboard (Claude only), script screen | Writing quality, JSON schemas, prompt plumbing |
| M2 | Cast design + stills + cast review gate | Image adapter, consistency plates |
| M3 | **AI UGC** end to end: TTS, shot prompts, Seedance render, QA, assembly, captions, download | Whole pipeline on the simplest format |
| M4 | Review screen: notes → Fix (single-shot re-render), finish controls, versions | Edit loop |
| M5 | `voiceover` formats: Claymation, Whiteboard, Rubber hose, Storybook | VO-first timing, music bed |
| M6 | `dialogue` formats: Drama, Episode, Baby drama, 3D Story, Game cutscene, Podcast | Multi-character lip-sync |
| M7 | `song` format: Singing ad | Music gen + beat cutting |
| M8 | Credits, estimates, budget gates, library, admin metrics | Ready to charge |

---

## 12. Open questions for Ethan

1. Our keys + credits, or customer brings their own engine key (Edytr does the latter)? Spec assumes ours.
2. Which voice provider is primary: ElevenLabs or Fish Audio?
3. Default resolution 720p (Seedance 2.5 max today) or add an upscaler pass for 1080p?
4. Do we show the script screen by default, or skip straight to cast for users who pasted a full script?
5. Public names for "Pixar story" and "Game cutscene" (trademark-safe).
