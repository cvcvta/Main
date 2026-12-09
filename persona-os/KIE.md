# Running the Ad Studio on Kie

This replaces the "v1 provider" column in SPEC 4.2. **Kie is the only render engine.** Claude does the
writing; Kie does images, video, voice, music, transcription and sound effects.

> **Verify before building.** kie.ai and docs.kie.ai could not be reached from the session that wrote this, so
> the endpoints, model names and parameters below come from Kie's API as last known. They are not checked
> against the live docs. Every value that must be confirmed is marked **[verify]**. Kie adds and renames
> models often. Open the model's page in the Kie market, copy its exact `model` string and input fields into
> `kie/models.ts`, and nothing else in the code needs to change.

---

## 1. Kie basics

| Item | Value |
| --- | --- |
| Base URL | `https://api.kie.ai` |
| Auth | Header `Authorization: Bearer <KIE_API_KEY>`. Server-side only; never in the browser. |
| Create a job (most models) | `POST /api/v1/jobs/createTask` body `{ "model": "...", "callBackUrl": "...", "input": { ... } }` → `{ code: 200, data: { taskId } }` |
| Check a job | `GET /api/v1/jobs/recordInfo?taskId=...` → `data.state` = `waiting` / `queuing` / `generating` / `success` / `fail`; on success `data.resultJson` is a **JSON string** containing `resultUrls: [...]`; on fail `failCode`, `failMsg` |
| Veo (own endpoints) | `POST /api/v1/veo/generate`, `GET /api/v1/veo/record-info?taskId=` → `data.successFlag` (0 generating, 1 success, 2/3 failed), `data.response.resultUrls` **[verify]** |
| Suno (own endpoints) | `POST /api/v1/generate`, `GET /api/v1/generate/record-info?taskId=` → `data.status` (`SUCCESS` when done), `data.response.sunoData[]` with `audioUrl`, `duration`; word timings via `POST /api/v1/generate/get-timestamped-lyrics` `{ taskId, audioId }` → `alignedWords[]` **[verify]** |
| Credits | `GET /api/v1/chat/credit` → `data` = remaining credits **[verify]** |
| Webhook | Every create call accepts `callBackUrl`. Kie POSTs the same shape as the record endpoint when the job ends. Use it, and keep polling (every 10 s for video, 3 s for images and audio) as a fallback. |
| Inputs | Kie takes **public URLs** for images, audio and video. Serve our assets from R2/S3 with public or long-lived signed URLs and pass those. Kie's own upload API (`file-url-upload` / `file-stream-upload`) is only needed if we can't serve a URL; uploaded files expire after a few days **[verify]**. |
| Outputs | Result URLs are **temporary**. Copy every result into our storage the moment the job succeeds, and store our copy's URL, never Kie's. |
| Errors | Non-200 `code` on create = rejected (bad params, no credits, content filter). Do not auto-retry a content-filter rejection; mark the shot `needs_user`. Retry network errors and 5xx with backoff, at most 3 times. |

---

## 2. Which Kie model does each step

| Step | Job | Kie model (candidate) [verify all] | Key input fields |
| --- | --- | --- | --- |
| 5 | Face plates, sheets, location plates, product plate | `nano-banana-pro` (best consistency); fallback `google/nano-banana-edit` or `bytedance/seedream-v4-edit` | `prompt`, `image_input` (reference URLs, up to 8), `aspect_ratio`, `resolution` (`1K`/`2K`/`4K`), `output_format` |
| 6 | Dialogue / VO voices | `elevenlabs/text-to-speech-multilingual-v2` (or v3 if listed) | `text`, `voice`, `stability`, `similarity_boost`, `style`, `speed`, `timestamps: true`, `previous_text`, `next_text`, `language_code` |
| 6 | Song (Singing ad) | Suno `V5` via `/api/v1/generate` | `customMode: true`, `prompt` (= lyrics), `style`, `title`, `instrumental: false`, `model`, `vocalGender` (`f`/`m`), `callBackUrl` |
| 6 | Music bed | Suno `instrumental: true` | `style`, `title`, `model` |
| 6 | Sound effects | `elevenlabs/sound-effect-v2` | `text`, `duration_seconds`, `prompt_influence`, `loop` |
| **7a (new)** | **Start frame for each shot** | `nano-banana-pro` | `prompt`, `image_input` = [character sheet(s), location plate, product plate] |
| 8 | **Talking / singing shots** (lip-sync) | `kling/ai-avatar-pro` or `infinitalk/from-audio` | `image_url` (start frame), `audio_url` (the line), `prompt` (performance), `resolution` |
| 8 | **Action shots** (no lip-sync) | Kling image-to-video (newest listed, e.g. `kling-2.6/image-to-video` or 3.0), or Seedance image-to-video, or Veo 3.1 first-frame | `prompt`, start frame URL (`image_urls` / `image_url` / `imageUrls`), `duration`, `aspect_ratio`, `sound` |
| 9, 10 | Lip-sync check, final word check | `elevenlabs/speech-to-text` | `audio_url`, `language_code`, `diarize`, `tag_audio_events` |
| 10 | Clean up VO / dialogue | `elevenlabs/audio-isolation` (optional) | `audio_url` |
| 10 | 1080p export (optional) | Topaz video upscale, if listed | `video_url`, `upscale_factor` |

All model strings live in `kie/models.ts`. To switch a step to another model, edit that one file.

---

## 3. What changes in the pipeline on Kie

The earlier workflows assumed one Seedance call per shot with all references attached (`@image1`, `@audio1`).
Kie's most reliable route is a **two-call shot**:

```
              character sheet(s) + location plate + product plate
                                     │
   7a  START FRAME  ── nano-banana-pro ──►  one still: the exact first frame of the shot
                                     │
          ┌──────────────────────────┴───────────────────────────┐
   8  TALKING / SINGING shot                              ACTION shot
      lip-sync model: start frame + line audio            image-to-video: start frame + motion prompt
      (kling ai-avatar / infinitalk)                       (kling / seedance / veo)
```

Why:
- **Identity is solved in the still**, where it's cheap to re-roll (cents, seconds). Video only adds motion.
- Lip-sync models take our exact TTS audio, so the voice stays the same across every shot.
- Video prompts get short and reliable: no face descriptions, no `@image` tags.

**New approval gate: storyboard frames.** After cast approval, generate every shot's start frame and show
them as a storyboard. The user approves or notes each frame **before any video is rendered**. This replaces
"approve shot 1" as the main spend gate (keep shot 1 as a final check on long ads).

> If Kie lists a Seedance 2.x **reference-to-video** model with audio input, it can replace both calls for
> talking shots. Test it against the two-call route on the same shot and keep whichever wins.

### Shot types (the storyboard must tag every shot)
| `shot_type` | Used by | Calls |
| --- | --- | --- |
| `talk` | dialogue formats, UGC, Podcast | 7a start frame → lip-sync model with the line audio |
| `sing` | Singing ad (1 to 2 shots) | 7a start frame → lip-sync model with the song segment |
| `action` | everything else, all VO formats, all B-roll | 7a start frame → image-to-video, sound off or SFX only |
| `insert` | product close-ups | 7a start frame (product plate as main ref) → image-to-video |

Add `shot_type` to the `Shot` schema (already added in `schemas/pipeline.schema.json`).

---

## 4. Prompt directions for Kie

### 4.1 Start frame (7a): image prompt
Send the references in this order and name each one in words, in the same order:
```
image_input: [ <character A sheet>, <character B sheet>, <location plate>, <product plate> ]

<STYLE LOCK from formats.json, unchanged>
Image 1 is <A name>: keep the exact face, hair, skin and wardrobe. Image 2 is <B name>: same.
Image 3 is the location: keep the exact room, layout and light direction. Image 4 is the product: keep the exact
bottle shape, colours and label text "<on-pack text verbatim>".
Frame: <framing> on a <lens>, <aspect>. <Who is where, facing which way>, <what each is doing at the
first moment of the shot>, <expression>. <Product position>. <Light>.
No text, no watermark, no extra people.
```
Rules: maximum 4 references (more makes identity drift). Speaking characters need the **mouth visible and
closed or neutral**, with no hands or mics in front of it. Lip-sync models fail on hidden mouths.

### 4.2 Talking / singing shot (lip-sync model): prompt
The face and audio are fixed, so the prompt only directs performance and camera. Keep it to 2 to 4 sentences:
```
<Name> speaks to <camera / the other person>, <emotion>, <gesture timeline: e.g. raises the receipt on the first
words, drops it and leans in at the end>. <Camera: slight handheld wobble / static tripod / slow push-in>.
Natural blinking, subtle head movement. Nobody else speaks.
```
Inputs: `image_url` = start frame, `audio_url` = the line (UGC: phone-EQ version; podcast: studio-EQ version).
Duration follows the audio, so trim the line file to exactly what should be said (0.2 s head, 0.3 s tail).

### 4.3 Action shot (image-to-video): prompt
```
<one-line style reminder, e.g. "Stop-motion claymation, motion on twos">.
0-2 s: <action>. 2-5 s: <action>. <Camera move>. <Light change if any>.
Characters keep the same face and clothes as the first frame. <Format negatives: no speech / mouths closed,
no on-screen text, no watermark>.
```
Keep it under 800 characters. Never re-describe faces; the start frame does that. Pick `duration` = the
storyboard's shot length rounded **up** to the model's allowed values (often 5 or 10 s), then trim in the cut.

### 4.4 Voice casting on Kie
Kie's ElevenLabs route takes **preset voice names**; custom voice design is not available through Kie
**[verify]**. So step 6 "voice design" becomes **voice casting**: Claude picks a preset from our catalog by the
character's voice description.
- Store the catalog in the DB (`voice_name`, gender, age, accent, tone tags), seeded from Kie's voice list.
- Add a "voice" dropdown with a play button on each character card at cast approval.
- Same character means the same voice in every shot and every episode. Store it on the character asset.
- If a format needs voices the presets can't do (toddler-safe adult voices are fine; 1930s announcer may
  not be), use ElevenLabs directly for that one format later. Don't block v1 on it.

Settings by format: dialogue `stability 0.4, style 0.4`; UGC `0.35 / 0.3`, `speed 1.05`; narrators
`0.6 / 0.2`; game cutscene `0.7 / 0.0` (flat). Always `timestamps: true` (captions and the word check need it).

### 4.5 Song (Suno via Kie)
```
POST /api/v1/generate
{ "customMode": true, "instrumental": false, "model": "V5",
  "title": "<song title>", "style": "<genre, BPM, vocal type, instruments, mood>",
  "prompt": "[Verse]\n...\n[Chorus]\n...", "vocalGender": "f", "callBackUrl": "..." }
```
Suno returns 2 takes. Fetch `get-timestamped-lyrics` for both, and pick the one where the STT/aligned words
contain the product name. Show both to the user only if both pass.

---

## 5. Inputs the website must collect

### 5.1 Every format
| Input | Required | Where it is used |
| --- | --- | --- |
| Brand name | yes | all writing prompts |
| Website URL **or** brand doc (PDF/DOCX/MD) | one of them | brand profile (voice, audience, claims) |
| Product name | yes | script, start frames |
| **Product photo**: clean, front-facing, label readable, at least 1024 px; 2 to 3 angles is better | yes | product plate (step 5); the single most important upload |
| On-pack text, typed exactly | yes | every product prompt (models misspell labels otherwise) |
| Product URL, price, offer, CTA | offer/CTA recommended | script |
| Brief **or** full script | yes | step 1 |
| Must-say lines, words to avoid, claims we can't make | optional | script, compliance flags |
| Format, length, aspect ratio, language | yes (defaults offered) | everything |
| Reference ad (MP4/MOV) | optional | pacing and hook analysis only |

### 5.2 Extra inputs by format
| Format | Extra inputs (ask on the brief screen) | Choices made during the run |
| --- | --- | --- |
| AI UGC | Creator gender and age range; setting (car, kitchen, bathroom, gym, office) | Pick 1 of 4 generated creators; pick voice |
| Drama | Setting or genre (optional) | Approve cast and voices |
| Episode | Series name; "new series" or continue an existing one | Approve series bible on episode 1; returning cast skips casting |
| Baby drama | Adult genre (boardroom, mafia, courtroom, reality show) | Approve cast (check toddler age read) |
| 3D Story | Main character type (optional) | Approve cast |
| Game cutscene | Setting (city, desert, penthouse) | Approve cast |
| Podcast | Host and guest vibe (optional) | Approve 2 cast, 2 voices |
| Singing ad | Music genre (or "pick for me"), vocal gender | Pick 1 of 3 song concepts; pick 1 of 2 song takes |
| Claymation | Setting (optional) | Approve cast and narrator voice |
| Whiteboard | **Key numbers or facts to draw** (e.g. "$7 a day = $210 a month") | Approve drawings (start frames) |
| Rubber hose | Product in colour at the end: yes/no | Approve cast and narrator |
| Storybook | History topic or angle (optional); a source link for each fact (recommended) | **Fact approval** checkbox on the script screen |

### 5.3 Inputs the system makes for itself (nothing for the user to do)
Brand profile, script, storyboard (with `shot_type`), cast plan, all plates, voice picks, line audio with word
timings, start frames, clips, QA reports, captions, final mix.

---

## 6. Format-by-format routing on Kie

> **Drama uses its own route** (`workflows/drama-kie.md`): Higgsfield's Short Drama method on Kie. Clips of
> 4 to 30 s with several shots, where the characters speak natively. There are no start frames, separate voice lines or lip-sync.
> Builders: `stillInput()`, `dramaClipInput()`, `clipSeconds()`, `speechWindow()` in `kie/models.ts`.

| Format | Talk/sing shots | Action shots: first choice → fallback | Notes |
| --- | --- | --- | --- |
| AI UGC | lip-sync (`kling/ai-avatar-pro`) | Kling i2v → Seedance i2v | Prompt "handheld phone wobble" in both; pour/insert shots are action |
| Drama | **No lip-sync route.** Whole multi-shot clips with native speech: `bytedance/seedance-2-5` | none | See `workflows/drama-kie.md`: sheets + voice samples as scoped @Image/@Audio refs, 2 s black reference clip, pilot clip first |
| Episode | lip-sync | Kling i2v → Veo 3.1 | Title card is an action insert with no people; the text is added in the cut |
| Baby drama | lip-sync, **lines ≤ 4 s** | Kling i2v | Lip-sync on toddlers is weakest; more reactions, fewer talking shots |
| 3D Story | lip-sync | Seedance i2v → Kling i2v | Check the lip-sync model keeps the 3D style (some go photoreal) **[test]** |
| Game cutscene | lip-sync | Kling i2v | Prompt "minimal facial movement, stiff"; static camera |
| Podcast | lip-sync | Kling i2v (reaction cutaways) | Mic below chin in every start frame |
| Singing ad | lip-sync with song segment (1 to 2 shots) | Seedance i2v → Kling i2v | All B-roll is action; cut on beat |
| Claymation | — | Seedance i2v → Kling i2v | "Motion on twos" in every prompt; sound off |
| Whiteboard | — | Kling i2v with **start = blank board, end = finished drawing** if the model takes a last frame; else Veo first-and-last-frames | If handwriting fails, animate the words as an overlay in the cut |
| Rubber hose | — | Seedance i2v → Kling i2v | "Strictly black and white, flat 2D" every prompt |
| Storybook | — | Kling i2v (subtle) | "Subtle parallax only"; 5 s clips |

---

## 7. Costs

Kie bills in credits per call, with a fixed price per model and duration **[verify on each model page]**. Put
each model's credit price in `kie/models.ts` (`credits` field) and estimate per ad as:

```
estimate = cast stills (≈ 4 per character + 1 per location + 1 product) × image price
         + start frames (1 per shot, × 1.3 for re-rolls) × image price
         + talk shots × lip-sync price per second × seconds
         + action shots × i2v price per clip (× 1.35 for re-rolls)
         + TTS characters + song (if any) + STT
```

Read `GET /api/v1/chat/credit` before each paid stage. Stop and alert an admin when the balance can't cover
the stage. Never fail the customer's ad halfway for lack of credits.

---

## 8. Engineer checklist

1. Put `KIE_API_KEY` in server env. Create `/api/kie/callback` (verify the task exists, then advance the workflow).
2. Open each model page in the Kie market and confirm the `model` string, input field names, allowed
   durations/aspects and credit price. Update `kie/models.ts`.
3. Run `kie/client.test.ts` (mocked), then a live smoke test: one image, one TTS line, one 5 s i2v, one lip-sync.
4. Build UGC end to end on the two-call shot route, then follow SPEC milestones.
