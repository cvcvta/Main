# Drama ads on Kie: the full workflow

This is the **Higgsfield Short Drama method, rebuilt so every generation runs on Kie**. It has the same story
logic, the same character sheets, the same 12-part clip prompt and the same user stops. What changes is the
models, the request shape and the cost control.

Worked example: Brightside cold brew, "The Receipt". Maya (32) catches Jon (33) spending $210 a month on
lattes, and he wins her back with a Brightside cold brew. It runs 29 s in 9:16, as 2 clips.

> **Source of the Kie contract.** docs.kie.ai could not be reached from the session that wrote this. The
> Seedance and gpt-image-2 field names come from our drama-ad-machine SOP, which has run real drama ads on Kie.
> Those field names are tested in production but not checked against today's docs. Items still marked
> **[verify]**: credit prices, and whether `480p` is accepted.

---

## What is different from Higgsfield

| | Higgsfield Short Drama | **Persona OS on Kie** |
| --- | --- | --- |
| Clip model | `seedance_2_5`, `omni_reference` | `bytedance/seedance-2-5` |
| References in a clip | `medias[]` with roles, "Image reference 1 (…)" lines | `reference_image_urls` (max 5), named in the prompt as `@Image1…@Image5`, each with a **scope line** |
| Keeping voices the same | Voice card text only | Voice card text **plus a 6 to 9 s voice sample per speaker** (`reference_audio_urls`, max 2, `@Audio1`, `@Audio2`) |
| Cost trick | 480p draft, then 1080p from `draft_job_id` | **2 s black clip** in `reference_video_urls` (much cheaper takes) + **pilot clip first** |
| Draft → final | Same take re-rendered at 1080p | No draft mode. Every clip is made once at **720p** and that is the final. Optional upscale later. |
| Pictures | soul_2 + seedream_v5_pro | `gpt-image-2-text-to-image` + `gpt-image-2-image-to-image` (max 3 refs) |
| Voices | none (model invents from the card) | `elevenlabs/text-to-speech-multilingual-v2` on Kie, preset voices |
| Word check | not offered | `elevenlabs/speech-to-text` on Kie, transcript vs script |

**Why the pilot replaces the draft.** On Kie, a cheap draft can't be "promoted" to a final, because a
re-render is a new performance. So we prove the whole setup on **one clip** (the longest two-hander) before
spending on the rest. That clip covers both voices, the location and the shot grammar.

---

## The Kie jobs for this ad

| # | Job | Kie model | Count |
| --- | --- | --- | --- |
| 1 | Face, per character | `gpt-image-2-text-to-image`, 3:4, 2K | 2 |
| 2 | Outfit flat-lay, per character | `gpt-image-2-text-to-image`, 3:4, 2K | 2 |
| 3 | Character sheet (face + outfit → 3 panels) | `gpt-image-2-image-to-image`, 16:9, `input_urls` [face, outfit] | 2 |
| 4 | Location, empty | `gpt-image-2-text-to-image`, **9:16**, 2K | 1 |
| 5 | Product | the user's own photo, uploaded once, never redrawn | 0 |
| 6 | Voice sample, per speaker | `elevenlabs/text-to-speech-multilingual-v2` | 2 (+ 2 alternates each if the user asks) |
| 7 | Clips | `bytedance/seedance-2-5`, 720p, 9:16, audio on | 2 (pilot + 1) |
| 8 | Word check | `elevenlabs/speech-to-text` on each clip | 2 |

Code: `kie/models.ts` has `stillInput()`, `dramaClipInput()`, `clipSeconds()` and `speechWindow()`.
`kie/client.ts` creates jobs, polls them and records `creditsConsumed`.

---

## Step 0: setup screens (user, about 1 min)

These are the same as Higgsfield, minus the quality question:
- **Screen 1:** what do you have (a script / an idea / show me ideas), step by step or full auto, edit the film
  (tighter cut free / plus music / no).
- **Screen 2, after Claude reads the script:** look (15-look gallery; Cinematic is the default), format,
  subtitles, and ages only for people the script leaves without one.
- **From Persona OS onboarding:** brand, product, product photo, offer, link.

## Step 1: the plan (Claude) → STOP 1

Claude stages the script. It decides:
- the people, each with an age, a role and a voice card;
- the places, with their light sources and a wall map;
- the props: the product, plus any object the story turns on;
- who stands where at each line;
- the hook, the turns, and at most one clip per 15 s started.

Screen time is words ÷ 3 + 0.3 s a line.

```
Brightside, "The Receipt": about 29 s, 2 clips, 720p.
People: Maya (32), Jon (33).   Places: the apartment kitchen.   Things: the Brightside bottle, Maya's phone.
1. Kitchen, 14 s: Maya confronts Jon with the latte bill and the Tuesday receipt.
2. Kitchen, 15 s: Jon makes her a Brightside cold brew; she forgives him, partially.
Next: pictures and voices (about [N] credits). Nothing is charged yet.
[Yes, make the cast]  [Change something]
```

## Step 2: pictures and voices (Kie) → STOP 2

Send every face, outfit and location job at once. Send each sheet as soon as its face and outfit are done.
Voice samples run alongside.

### Maya: face (`gpt-image-2-text-to-image`, 3:4)
```
front-view shot, face close up of a stunningly beautiful 32 years old African American woman, with model
facial features, deep brown skin, dark brown eyes, natural skin texture, and short, coily black hair worn
naturally and brushed back from the face. She has a glamorous appearance and a natural, self-assured
expression, wearing a simple neckline outfit. Head-and-shoulders, whole head and hair visible, seamless bright
white studio backdrop, soft even light on both sides of her face, neutral colour, true-to-life realism, gaze
locked on the lens. Cinematic live action, natural skin and motivated lighting. Restrained warm practical
lights and cool shadows.
```

### Maya: outfit flat-lay (`gpt-image-2-text-to-image`, 3:4)
Use the same prompt as Higgsfield's flat-lay: a rust linen shirt, olive trousers and tan loafers on stone-grey linen. It is
in full in `drama-higgsfield-method.md`.

### Maya: sheet (`gpt-image-2-image-to-image`, 16:9, `input_urls: [face, outfit]`)
Use Higgsfield's 3-panel sheet prompt word for word: the front from the neck down, the full back, and a head-and-shoulders
panel. "The first attached reference image" is the face, and "the second" is the outfit. Jon is made the same way, with wavy
light-brown hair, a short beard, a navy tee, grey joggers and white sneakers.

### Kitchen: location (`gpt-image-2-text-to-image`, **9:16**)
This is in English, because the Chinese prose was a Seedream habit. It is vertical so it matches the clip frame.
```
A candid iPhone photo of an empty small modern apartment kitchen in the early morning, vertical 9:16, shot from standing eye height near the doorway, looking toward the window and the counter. The kitchen is about four metres wide and three deep. On the left wall, one large white-framed window showing the building opposite and a pale blue sky; low warm-gold morning sun comes through it and lays one clear band of light across the counter. The far wall has white subway tiles above a light wood counter with a steel sink, an electric kettle and one potted plant; an open wooden shelf above holds a few white mugs. Far right, a closed silver two-door fridge, its corner in soft shade. Near right, the doorway to the hall. The middle of the frame is open light wood floor. Ceiling light off. Natural light only, flat contrast, fine sensor grain, no retouching. NOBODY in frame, no people, no shadows of people, no text, no readable labels.
```
**One-room law:** if the film needs another angle of this kitchen, make it image-to-image *from this picture*
("THE EXACT SAME kitchen, now seen from ..."). Never make a second picture of the same room from text.

### Product
Upload the user's own product photo once. Use our storage URL, or Kie's `file-stream-upload` if it has to be
Kie-hosted. That photo is `@Image4` in every clip that shows the product. Never re-describe its colours.

### Voice samples (`elevenlabs/text-to-speech-multilingual-v2`)
Claude picks a preset by the voice card. The sample text **contains the hard words** (the brand, any medical
or odd words), so the user hears the pronunciation risk now, not in the film. Keep each sample 6 to 9 s.
```json
{
  "model": "elevenlabs/text-to-speech-multilingual-v2",
  "input": {
    "text": "Two hundred and ten dollars. On coffee. Brightside cold brew? ...Fine. You're forgiven. Partially.",
    "voice": "<preset picked for: woman about 32, low warm alto, dry, American>",
    "stability": 0.4, "similarity_boost": 0.75, "style": 0.4, "speed": 1.0,
    "timestamps": true, "language_code": "en"
  }
}
```

**STOP 2 screen:** the user sees the two sheets, the kitchen and the product, plus a play button per voice.
They check three things:
- Each person looks the same in all their pictures.
- The two people are easy to tell apart by hair or facial hair.
- Each voice fits and says "Brightside" correctly.

> `Make the pilot clip (clip 1, 14 s)?` **Go (recommended)** · Remake a picture · Try another voice

---

## Step 3: the clip prompts (Claude)

The rules are the same as Higgsfield:
- One place per clip, 4 to 30 s. Length = the last line's end + 2 s, rounded up.
- Silent shots run 1 to 2.5 s. A speaking shot lasts as long as its line.
- Speech window = words ÷ 3 + up to 0.5 s.
- The voice card is repeated word for word on each speaker's first line.
- In 9:16, faces stay close and are cut at the collarbones. Stage in depth.

The prompt keeps the **same 12 parts in the same order**. On Kie, part 4 (references) becomes **scope lines**,
and three more rules join the restrictions.

| Part 4 on Kie | Why |
| --- | --- |
| `Use @Image1 only for the kitchen … ignore anything else` | Location first, always. |
| `Use @Image2 only for Maya … ignore its grey backdrop and panel layout` | Otherwise the sheet's grey backdrop and panel layout leak into the shot. |
| `Use @Audio1 only for Maya's voice timbre and accent … never their words` | The sample sets the voice. The model still acts the line. |
| `Ignore the reference video entirely.` | Required with the black clip. `dramaClipInput()` refuses a prompt without it. |

**Fixed slots:** Maya is always `@Image2` / `@Audio1` and Jon is always `@Image3` / `@Audio2`, in every clip of the
film. Never reorder them by who speaks first, or the voices drift.

Restrictions added on Kie (these come from takes that failed):
- **Each line once, in order, right speaker; the listener's mouth stays closed.**
- **Eyeline is geometry:** in close singles the speaker is shown in three-quarter view, looking just off-frame
  beside the lens. If a shot still comes back frontal, put the listener's shoulder soft in the foreground.
- **Object physics:** every hand prop is held or resting on a surface. It never floats and never appears twice.
- **Body–furniture gap** for anyone standing at a counter.
- No hands counting on fingers or pointing. No readable screens: Maya's phone screen faces away or is unreadable.

### Clip 1: the full prompt as sent (14 s, pilot)
```
STRICT RULE: Absolutely no music, only diegetic sounds.
Realism cinematic, real skin with pores and small marks, natural eyes, people and set lit only by this place's named sources: the tall window on the left wall, low early-morning sun falling across the counter and onto the faces from the left, the far corner by the fridge in soft shade; soft contrast, warm muted palette; still, clear air.
Framed on the rule of thirds, with a light anamorphic lens character: softly oval out-of-focus highlights in the background, and a fine 35mm film grain.
Use @Image1 only for the kitchen: walls, window, counter, fridge and doorway 100% as in it; ignore anything else in it.
Use @Image2 only for Maya: face, hair, body and clothes 100% as in it; ignore its grey backdrop and panel layout.
Use @Image3 only for Jon: face, hair, body and clothes 100% as in it; ignore its grey backdrop and panel layout.
Use @Audio1 only for Maya's voice timbre and accent. Use @Audio2 only for Jon's voice timbre and accent; never their words.
Ignore the reference video entirely.
Continuity: Maya is clean and unchanged from the reference, with no stain, mark or damage; Jon is clean and unchanged from the reference, with no stain, mark or damage.
In frame only: Maya and Jon. The window on the left wall, the counter and sink along the far wall, the fridge far right, the doorway near right. Maya at the counter, viewer-left, near; Jon by the doorway, viewer-right, far, three steps from her. Eyelines never at the camera.
Opening: Maya leaning on the counter, her phone in both hands; Jon mid-stride through the doorway, car keys in his right hand, three steps from her.
Maya speaks aloud 2 times between 1.6s and 11.9s and never again; silent before 1.6s and from 11.9s to the end.
Jon speaks aloud 1 time between 5.7s and 7.5s and never again; silent before 5.7s and from 7.5s to the end.
Maya is out to make Jon own the coffee bill; once he dodges she lays down the proof, with grit.
Jon is out to slip past the blame; once the receipt is named he decides to stop dodging, with resilience.
Pace: quick and dry; every shot opens in motion, a beat only where a line lands.
S1 0.0-1.5s · medium_wide, from the far end of the counter looking toward the doorway, eye level, slow push-in · Maya, near left, lowers her phone from her face; Jon, far right, steps in through the doorway, keys swinging in his hand; the sunlit window behind Maya.
S2 1.5-5.5s · close, cut at the collarbones, three-quarter from Jon's side, eye level, slow push-in · Maya turns the phone screen toward Jon, her other hand flat on the counter; her voice begins at 1.6s; her look passing right of the lens, level; only the sunlit window behind her.
S3 5.5-7.6s · close, cut at the collarbones, three-quarter from Maya's side, slightly high, handheld · Jon stops by the fridge, the keys going still in his hand; his voice begins at 5.7s; his look passing left of the lens, level; only the fridge door behind him.
S4 7.6-12.0s · close, over Jon's soft right shoulder in the near foreground, slightly low, slow push-in · Maya sets the phone face down on the counter and folds her arms; her voice begins at 7.7s and ends at 11.9s; her look passing right of the lens, level; Jon's shoulder soft near right.
S5 12.0-14.0s · close, cut at the collarbones, from the front, slightly high, slow push-in · Jon's eyes go down to the phone on the counter and stay there, his free hand rising to rub the back of his neck; only the fridge door behind him.
All speech is in English. Only the words inside double quotation marks are ever spoken aloud; every voice direction and every other word of this text stays silent.
S2 (1.6-5.4s) Maya to Jon, a woman's voice of about 32, a low warm alto, dry, American, stunned and quiet: "Two hundred and ten dollars. On coffee. In one month."
S3 (5.7-7.5s) Jon to Maya, a man's voice of about 33, a light tenor, quick, American, defensive: "That's... not all me."
S4 (7.7-11.9s) Maya to Jon, deadpan and low: "Jon. There's a receipt from Tuesday. Two lattes. You were alone."
No speech in S1, S5.
Restrictions:
- No music of any kind: no score, no soundtrack, no background music, no melody, no drone, no pad, no sting, no swell.
- No added sound effects: no whoosh, no boom, no impact hit, no riser.
- Only diegetic sound: the characters' voices and the natural sounds of this place.
- Each quoted line is spoken once, in the order written, by the named speaker only; while one person speaks the other's mouth stays closed. Accurate lip sync.
- No words but the quoted lines; outside their windows no one on screen speaks, whispers or mouths a word.
- In every close single the speaker is seen in three-quarter view, looking at the other person just off-frame beside the lens; never into the lens.
- The phone is always held in a hand or lying flat on the counter; it never floats or appears twice. A clear gap between Maya's body and the counter.
- No subtitles, captions or on-screen text. No identity drift, no face or clothing changes.
```

### Clip 2: what changes (15 s)
```
STRICT RULE: Absolutely no music, only diegetic sounds.
[style line + light sentence + look line: word for word as in clip 1]
Use @Image1 only for the kitchen ... (same as clip 1)
Use @Image2 only for Maya ... (same as clip 1)
Use @Image3 only for Jon ... (same as clip 1)
Use @Image4 only for the Brightside bottle: shape, cap, label and lettering 100% as in it; ignore its background.
Use @Audio1 only for Maya's voice timbre and accent. Use @Audio2 only for Jon's voice timbre and accent; never their words.
Ignore the reference video entirely.
[cast/where, opening state, speech budgets, intentions, pace]
S1 0.0-1.5s · medium, eye level · Maya, near left, arms folded, watches Jon; Jon soft far right pulls the fridge door open.
S2 1.5-4.8s · medium, from beside the counter, slightly low · Jon lifts the Brightside bottle out of the fridge and holds it up at chest height toward Maya; his voice begins at 1.6s.
S3 4.8-7.0s · close insert, high · Jon's hand tilts the bottle over a glass of ice on the counter, label toward camera; dark coffee pours over the ice.
S4 7.0-9.0s · medium · Jon pours milk in, the coffee clouding, and slides the glass across the counter to Maya.
S5 9.0-10.6s · close, cut at the collarbones · Maya lifts the glass and sips through the straw, her eyes on Jon over the rim.
S6 10.6-12.6s · close, cut at the collarbones, slow push-in · Maya lowers the glass, the corners of her mouth pulling up; her voice begins at 10.7s.
S7 12.6-15.0s · medium_wide, slow push-in toward the bottle · the Brightside bottle sharp on the counter in the sunbeam, near centre; Maya and Jon soft behind it, Maya laughing, Jon's hand on the back of his neck.
S2 (1.6-4.7s) Jon to Maya, a man's voice of about 33, a light tenor, quick, American, sheepish: "Okay. New rule. I make yours. Every morning."
S6 (10.7-12.5s) Maya to Jon, a woman's voice of about 32, a low warm alto, dry, American, half laughing: "...Fine. You're forgiven. Partially."
No speech in S1, S3, S4, S5, S7.
Restrictions: as clip 1, plus: the bottle keeps its exact shape and label in every shot; it is always held or standing on the counter, never floating, never two bottles.
```

### The request (clip 1)
```json
{
  "model": "bytedance/seedance-2-5",
  "callBackUrl": "https://personaos.example/api/kie/callback",
  "input": {
    "prompt": "<the clip 1 prompt above>",
    "reference_image_urls": [
      "<kitchen.png>",
      "<maya_sheet.png>",
      "<jon_sheet.png>"
    ],
    "reference_audio_urls": [
      "<maya_voice.mp3>",
      "<jon_voice.mp3>"
    ],
    "reference_video_urls": [
      "<black_2s_916.mp4>"
    ],
    "duration": 14,
    "resolution": "720p",
    "aspect_ratio": "9:16",
    "generate_audio": true
  }
}
```
Clip 2 is the same request, with `duration: 15` and the product photo added as the 4th reference image.

**The black clip** is made once and kept in storage:
```
ffmpeg -f lavfi -i color=c=black:s=720x1280:r=24 -f lavfi -i anullsrc=r=48000:cl=stereo -t 2 \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest black_2s_916.mp4
```

**Save the `taskId` the moment `createTask` returns.** If the server restarts, resume by polling the saved id.
Never resubmit, because that charges twice.

---

## Step 4: the pilot → STOP 3

1. Render clip 1 only.
2. **Word check:** run `elevenlabs/speech-to-text` on the clip and compare it with the quoted lines. A brand name or
   number that is misheard once is flagged for the user's ear. It is not re-rolled automatically.
3. **Frame check:** take 1 frame a second and tile it into a strip. Look for face changes, lens looks, a floating
   phone, a body merging with the counter, and the wrong mouth moving.
4. Show the pilot with an honest note: "I checked the words and the frames. Please listen for the voices and timing."

> `Pilot looks right? Make the rest (clip 2, 15 s, about [N] credits).` **Go** · Fix clip 1 · Stop

The user's notes are folded into **every** remaining prompt, not just clip 1.

## Step 5: the rest of the clips and the join (Kie + server)

- Remaining clips render in parallel, each with the same word and frame checks.
- **Join:** scale every clip to 720×1280 at 24 fps with AAC 48k audio, use hard cuts, and level the loudness with
  `loudnorm I=-14:TP=-1.5`.
- **Trim:** use the word timestamps from speech-to-text. Trim the head and tail around speech, but don't tail-trim
  clip 2, because its payoff (the bottle in the sunbeam) comes after the last line.
- **Edit options:** tighter cut (free); subtitles from the transcript (free); music from Suno instrumental at
  about 0.25 under dialogue (paid); the end card with the product photo, "20% off your first order" and brightside.co.
- **Optional 1080p:** run a Kie video upscale on the joined film, if one is listed **[verify]**.

## Fixes (after the film is shown)

| The user says | What is made again |
| --- | --- |
| "Jon should look more guilty in clip 1" | Clip 1's prompt is rewritten and only clip 1 is rendered again (`clip1_v2`). The old take is kept. |
| "Maya's face changes in clip 2" | Clip 2 again. If it happens twice, remake Maya's sheet first. |
| "She says 'Brightside' wrong" | One re-roll. If it is wrong twice, **rewrite the line** so the word is spelled the way it sounds, or drop the word. Don't re-roll a third time. |

The assembler always uses the highest `_vN` of each clip.

---

## Cost on Kie

Kie prices per model and per second change, so **never hard-code them** **[verify]**. Store the price on each
`KIE_MODELS` entry and quote from it. After each job, record its real `creditsConsumed` from `recordInfo`.

For this ad the quote is built from:
- 7 picture jobs (4 text-to-image + 2 image-to-image + 1 location)
- 2 voice samples
- **29 s of Seedance 2.5 at 720p with the black reference clip** (most of the cost)
- 2 speech-to-text checks (cheap)

The plan shows the total. Stop 2 shows the pilot's price. Stop 3 shows the price of the rest.

## Build checklist (drama on Kie)

- [ ] Confirm on the Kie market: `bytedance/seedance-2-5` fields, 5-image and 2-audio limits, 30 s max,
      whether `480p` is accepted, and the price per second with and without the reference video.
- [ ] Make and store `black_2s_916.mp4`. Serve every reference as a public URL.
- [ ] Voice preset catalog (name, gender, age, accent, tone), with a play button on the cast screen.
- [ ] Persist `taskId` per job before polling; resume by id; webhook + polling fallback.
- [ ] Word check (speech-to-text) and a 1-frame-per-second strip per clip, both shown in the QC panel.
- [ ] Versioned clips (`_v2`, `_v3`); the assembler takes the newest; the old ones are kept.
- [ ] Stops: plan → cast and voices → pilot. Full auto skips the waits, but not the pilot check.
