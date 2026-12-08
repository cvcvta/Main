# Drama ads, the Higgsfield Short Drama method

This is how Higgsfield's Short Drama (`higgsfield.ai/short-drama`, and its `/drama-ads` workflow) makes a drama
film, worked through for our 30-second Brightside ad. It **replaces** the per-line voice + lip-sync route in
`drama.md` and `drama-walkthrough.html` v1 for the Drama format.

Source: Higgsfield's own `/drama-ads` instructions and their `script`, `pictures`, `clips` and `styles`
references, read through the Higgsfield connector on 2026-12-08. The rules below are theirs, summarised. The
Brightside prompts are ours, written to their templates.

---

## The idea in one paragraph

One generation makes a **whole clip of 15 to 30 seconds with several shots inside it, and the characters speak
in it** (Seedance 2.5 `omni_reference`, `generate_audio: true`). There is no separate voice track and no lip-sync
step. What keeps faces the same is a **character sheet** attached to every clip. What keeps voices the same is a
**voice card**, the same words on each speaker's first line in every clip. Clips render first as cheap 480p
**drafts**. The user watches the joined draft film, then the 1080p **final** is made from the approved drafts.

| | Old route (v1) | Higgsfield method |
| --- | --- | --- |
| Generations for a 30 s ad | 8 start frames + 8 clips + 5 voice lines | **2 clips** (+ the same pictures) |
| Voice | TTS per line, then lip-sync | Spoken by the video model, kept the same by a voice card |
| A fix | Re-render 1 short shot | Re-render the clip it's in (up to 30 s) |
| Cost control | Per shot | 480p draft first, 1080p only after approval |

---

## The stops (what the user sees)

```
Screen 1   What do you have? (script / idea / show me ideas) · Quality · Mode · Edit
Screen 2   Look (gallery of 15) · Format · Subtitles · Ages (only for people the script leaves unclear)
STOP 1     The plan + its price               → "Yes, make the pictures"
STOP 2     The pictures (sheets, places, props) → "Make the clips (about N credits)"
STOP 3     The draft film                     → keep it / fix clip N / make the 1080p final
(optional) The edited film: tighter cut (free), subtitles (free), music score (paid)
Close      Clip list with start times, credits spent, what's next
```

Two modes. In **Step by step** the user answers at each stop. In **Full auto** every stop is still shown, but
the run carries on and only stops for a cost over the plan or a lead with no usable picture.

Persona OS additions for ads (Higgsfield puts **no** titles or cards over the film): the brand end card with the
offer and CTA, and the product photo used as the product's picture.

---

## Screen 1 and 2: onboarding

| Question | Choices (recommended first) | Saved as |
| --- | --- | --- |
| What do you have? | A script · An idea · Nothing yet: show me ideas | the script, saved word for word |
| Quality | 480p draft · 720p · 1080p | `quality` |
| Mode | Step by step · Full auto | mode |
| Edit the finished film? | Tighter cut (free) · + music score · No | `edit_kinds` |
| Look | gallery of 15 looks (`realism_cinematic` is the default) | `style_id`, `style` |
| Format | 9:16 · 16:9 · 1:1 | `aspect_ratio` |
| Subtitles | No · Yes, burned in (free) | adds `subtitles` to `edit_kinds` |
| Ages | Only for people with no age in the script: leave unset · they're all adults · type ages | `age`, `age_source` |

**The 15 looks:** Higgsfield Cinematic (default), Coming of Age, K-Drama, Romantic comedy, 90's, Dark Academia
(live action); Anime, 2.5D, Classic 2D, Painterly 2D (2D); Furry, Classic 3D, Painterly 3D, CGI, Noir 3D (3D).
Each look has **picture words** added to every image prompt and a **style line** that opens every clip prompt.

**Age rules (enforced on every prompt).** An age comes only from the script or the user's own words, never
invented. A person with no age, under 18, or a creature is **protected**: plainly and fully dressed, no romance,
and every picture and clip they appear in gets a safety look before use.

---

## Step 1: the plan (Claude) → STOP 1

Claude reads the whole script and writes `plan.json`.

1. **People:** names and aliases, age with where it came from, role, and a **voice card** (sex, age, timbre,
   accent, manner). Example: `"a woman's voice of about 32, a low warm alto, dry, American"`.
2. **Places:** one per location, with its light sources and a map of its walls and landmarks.
3. **Props:** only objects the plot turns on, or that recur. **The product is always a prop.**
4. **States:** anything that lasts across lines (a wet shirt, a cut), with the script words that cause it.
5. **Scenes:** every line word for word, plus **blocking** (who stands where by a named landmark, holding
   what) and **staging lines**: what is physically true at a moment. Staging never adds a moment, never adds time.
6. **Hook:** the line the film opens on (in clip 1). **Turn** and **decisive line** for each scene.
7. **Clip outline:** about one clip per 20 to 30 s of a scene, at most one clip per started 15 s of film.

**Screen-time formula:** `seconds = words / 3 + lines × 0.3`. The fastest allowed speech is 3.5 words a second.
The whole script becomes one film. Never cut to a length, never split into episodes.

**Price:** quote one picture of each kind and one draft clip of each length, then show the plan screen.

```
Brightside, "The Receipt": about 29 s, 2 clips. Making it takes about 25-35 min. Nothing is charged yet.
People: Maya (32), Jon (33).
Places: the apartment kitchen. Things: the Brightside bottle, Maya's phone.
1. Kitchen, 14 s: Maya confronts Jon with the latte bill and the Tuesday receipt.
2. Kitchen, 15 s: Jon makes her a Brightside cold brew; she forgives him, partially.
Opens on: "Two hundred and ten dollars." Ends on: the bottle in the sunbeam, the two laughing.
Edit: tighter cut; end card with the 20% offer.
Cost at 1080p: pictures about 25 credits, 480p drafts about 87, 1080p final about 464: about 576 credits in all.
```
> `Make it? About 576 credits in all. I'll show you the pictures (about 25 credits) before any clip is made.`
> **Yes, make the pictures (recommended)** · Change something

(Credit figures use the rates in Higgsfield's instructions: a 480p draft clip is 3 credits a second, 720p is 7
a second, and a 1080p final is 16 a second on top of its draft. The pictures figure is an estimate. Always show
live quotes.)

---

## Step 2: the pictures → STOP 2

For a live-action look, each character is **three pictures**. Only the **sheet** goes into clips.

| Picture | Model | Size | References |
| --- | --- | --- | --- |
| Face | `soul_2` | 3:4, 2k | none |
| Outfit flat-lay | `soul_2` | 3:4, 2k | none |
| **Sheet** (3 panels: front from neck down, full back, head-and-shoulders) | `seedream_v5_pro` | 16:9, 2k | face, then outfit |
| Location: one wide view of the empty place | `seedream_v5_pro` | 16:9, 2k | none |
| Prop / product | `seedream_v5_pro` | 16:9, 2k | none (or the user's own photo, used as is) |

Drawn and 3D looks skip the face and outfit and make the sheet from text. Send every face, outfit, location and
prop together, then every sheet once its face and outfit are done.

**Roles set the face and the clothes.** Each character gets one role (underdog, protector, pure heart,
oppressor, impostor, witness, ally, functional). The role picks a fixed expression wording and a colour tone,
so a protagonist and an antagonist never share a tone. Maya is `ally` (warm: terracotta, olive, mustard). Jon is
`functional`, a wrongdoer of one moment (quiet: navy, grey).

**Line-up check:** two people who share a scene must differ at a glance, by hair colour, cut or texture,
or facial hair. Clothes alone don't count.

### Maya: face (fill only the slots; every other word is fixed)
```
front-view shot, face close up of a stunningly beautiful 32 years old African American woman, with model
facial features, deep brown skin, dark brown eyes, natural skin texture, and short, coily black hair worn
naturally and brushed back from the face. She has a glamorous appearance and a natural, self-assured
expression, wearing a simple neckline outfit. Head-and-shoulders, whole head and hair visible, seamless bright
white studio backdrop, soft even light on both sides of her face, neutral colour, true-to-life realism, gaze
locked on the lens. Cinematic live action, natural skin and motivated lighting. Restrained warm practical
lights and cool shadows.
```

### Maya: outfit flat-lay
```
A top-down flat-lay photograph of one complete women's outfit for a slim woman, laid out as a single dressed
figure on a plain light stone-grey linen background, in a vertical 3:4 frame, like a wardrobe department
continuity photograph. The outfit is three pieces: a shirt, trousers and one pair of shoes, each appearing
once. The garments are laid flat and empty, layered into one standing silhouette in the centre of the frame
from collar to footwear, the whole outfit inside the frame at full length with even empty space around it.
Contemporary, relaxed and practical, made for a weekday morning at home before work. At the top, a RUST
washed-linen button-up shirt, laid flat with its sleeves slightly spread: a soft point collar, mother-of-pearl
buttons, sleeves rolled once at the cuff. Below the shirt, OLIVE cotton straight-leg trousers at full length,
laid flat with soft natural folds, both legs reaching down to their hems. At the bottom, directly below the
trouser hems, one pair of TAN suede slip-on loafers, the two shoes side by side and touching, toes pointing
down. A warm palette of rust, olive and tan. Soft, even, neutral daylight from directly above, neutral white
balance, gentle natural shadows under each item, true-to-life colour and texture: matte washed linen, brushed
cotton twill, soft napped suede, with plain inner collars, linings and insoles. Clean, crisp, high-resolution
photograph.
```

### Maya: sheet (attach the face job, then the outfit job)
```
the first attached reference image is the single source of truth for this woman's face: the same facial
structure, brows, eyes, nose, lips and skin tone, a full likeness match to the first attached reference image.
the second attached reference image is the single source of truth for her clothes: the same garments, footwear
and accessories as in the second attached reference image, with their cut, construction, materials and
hardware, now worn on her body. With this exact woman in this exact outfit, create a horizontal three-panel
photographic character appearance sheet on a plain neutral light-grey studio backdrop with thin white vertical
separators, lit from the front by soft, even, diffused studio light, the same in all three panels and equal on
both sides of the face and body: a wardrobe fitting of a real actress in real clothes, cinematic live-action
realism, natural skin texture with visible pores, subtle photographic grain. A 32-year-old woman, a slim figure
with natural, unemphasised proportions. Her hair keeps the same black colour and short length as in the first
attached reference image, now styled natural and brushed back from the face. She wears a regular-fit RUST matte
washed-linen button-up shirt with a soft point collar, sleeves rolled once, tucked loosely at the front;
regular-fit OLIVE matte cotton twill straight-leg trousers; TAN matte suede slip-on loafers. Every material
reads as real linen, cotton and suede with visible stitching and a lived-in matte finish. The outfit sits in
warm, muted tones of rust, olive and tan. She stands straight in a relaxed, neutral pose with natural adult
proportions, the waist at the middle of the figure, arms loose at the sides; every hand is empty and relaxed.
Left panel: the front of the outfit from the neck down to the footwear, natural proportions, the head above the
crop, showing the shirt's buttons and rolled cuffs, the trouser front and the loafers. Centre panel: a
full-length rear view from head to footwear, showing the back of the hair, the shirt's back yoke and the
trouser seat and hems. Right panel: one large head-and-shoulders portrait with the whole head inside the frame
and clear space above it, the same face as the first attached reference image, her short coily hair brushed
back, the shirt's open collar at the neck, calm and neutral, eyes to the camera. Exactly one visible face
across the sheet, in the right panel only. The garments, materials, colours, hardware and footwear stay
identical across all three views.
```
Jon is made the same way: `functional` man with "a realistic, unpolished, everyday look true to his place in life
and a natural, neutral expression", wavy light-brown hair and a short beard (line-up contrast with Maya), NAVY tee,
GREY joggers, white sneakers.

### Kitchen: location (Higgsfield writes location prompts in Chinese prose, 350 to 600 characters)
```
电影剧照，都市家庭喜剧电影，画面明亮温暖，约三分之一处于柔和阴影中，主光源是左墙窗户射入的清晨暖金色阳光。一间现代小公寓厨房，约四米宽、三米深：左墙是一扇白色窗框的大窗户，窗外是对面楼和淡蓝色天空；远处墙面铺着白色地铁砖，前面是浅色木质台面和不锈钢水槽，台面上放着电热水壶和一盆绿植，台面上方挂着开放式木搁架，摆着几只白色马克杯；右侧远处是一台银色双门冰箱，门关着；近处右侧是通往走廊的门口，门关着。画面中景是空旷的浅色木地板，可自由走动。镜头为站立视线高度的广角全景，从近处门口一侧望向窗户和台面。清晨的阳光在台面上投下一道清晰的光带，天花板吸顶灯关闭，冰箱一角处于柔和阴影中。画面中没有任何人，没有人影。
```

### The product: Brightside bottle
**Best case: the user's own product photo is used as is** (`"given"`), never redrawn. Without one:
```
a cinematic live-action photograph of a 32 fl oz amber glass bottle of cold brew concentrate, a tall cylinder
about three times as tall as it is wide with rounded shoulders, a short neck and a black ribbed screw cap,
standing upright on a seamless neutral gray surface in a three-quarter view, filling most of the frame. A matte
black paper label wraps the middle third with white serif lettering reading exactly "BRIGHTSIDE", below it
"COLD BREW CONCENTRATE", and at the bottom "32 FL OZ". Dark coffee fills the bottle to the shoulder. Key light
from the upper left, a soft highlight running down the glass, warm amber light through the liquid at the
edges, a soft contact shadow under the base. no people, no other objects
```

**STOP 2 screen:** show every sheet, location and prop, then ask the user to check that each person looks the
same in all their pictures, that the clothes fit the story, and that people who share a scene are easy to
tell apart.
> `Make the clips for about 87 credits?` **Go: make the clips (recommended)** · Make a picture again · Stop here

---

## Step 3: the clips (Claude writes, Seedance renders)

### Clip rules
- A clip is **one place, 4 to 30 whole seconds**; aim for 20 to 30. A change of place is always a cut between clips.
- Split a long scene only after a completed line, on the listener's reaction. The next clip **opens on the
  other character**, with a shot that differs in size by two or more steps.
- `seconds` = the last line's end + 2, rounded up. Those 2 s play a reaction.
- **Silent shots are 1 to 2.5 s; a speaking shot lasts as long as its line.** One readable event per shot. A clip of up to 15 s has at most 15 shots. The longest shot is on the turn.
- **9:16 framing:** faces are close, cut at the collarbones. Stage in depth, never side by side. No sideways
  pans. Nothing goes more than 5 s without a close-up.
- **Positions are given by viewer side** (viewer-left/right, near/far) and kept across cuts. Eyelines pass beside the
  lens, never into it.
- **Speech window** = words / 3 + at most 0.5 s. A spare second gets filled with invented words, so plan tight.
- **Delivery** is one short manner. It never shares a word with the line, and never uses "flat" or "level".
- **No on-screen text** unless it's printed on a prop. Never a title, caption or label.

### The clip prompt: 12 parts, always in this order
1. Sound line (fixed) · 2. Style line (the look's, plus the scene's light sentence, word for word in every
clip of the scene) · 3. Look line (fixed, live action) · 4. Reference lines, one per attached picture, then
`Continuity:` · 5. Cast line + geography · 6. Opening state · 7. Speech budgets · 8. One intention sentence per
character · 9. Pace line · 10. Shot lines · 11. Audio lines · 12. Restrictions (fixed)

### Clip 1: the full prompt (14 s; attach: kitchen, Maya sheet, Jon sheet)
```
STRICT RULE: Absolutely no music, only diegetic sounds.
Realism cinematic, real skin with pores and small marks, natural eyes, people and set lit only by this place's named sources: the tall window on the left wall, low early-morning sun falling across the counter and onto the faces from the left, the far corner by the fridge in soft shade; soft contrast, warm muted palette; still, clear air.
Framed on the rule of thirds, with a light anamorphic lens character: softly oval out-of-focus highlights in the background, and a fine 35mm film grain.
Image reference 1 (location Kitchen): the Kitchen 100% as in the reference.
Image reference 2 (character Maya): Maya, face, hair, body and clothes 100% as in the reference.
Image reference 3 (character Jon): Jon, face, hair, body and clothes 100% as in the reference.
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
- No words but the quoted lines, each only inside its own Audio window; outside them no one on screen speaks, whispers or mouths a word.
```
Timing check: line 1 has 10 words, so 3.3 + 0.5 = 3.8 s (1.6 to 5.4). Line 2 has 4 words: 1.8 s. Line 3 has 11
words: 4.2 s. The last line ends at 11.9 s, + 2 = **14 s**.

### Clip 2: shots and audio (15 s; attach: kitchen, Maya sheet, Jon sheet, Brightside bottle)
It opens on the other character (Maya, medium) because clip 1 ended on a close of Jon.
```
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
```
The voice cards ("a woman's voice of about 32, a low warm alto, dry, American") are **word for word the same** as
in clip 1. That is the only thing keeping the voices consistent.

### The request (per clip)
```json
{
  "model": "seedance_2_5",
  "mode": "omni_reference",
  "aspect_ratio": "9:16",
  "duration": 14,
  "resolution": "480p",
  "draft": true,
  "generate_audio": true,
  "bitrate_mode": "high",
  "prompt": "<the 12-part prompt above>",
  "medias": [
    {"role": "image_references", "value": "<kitchen job id>"},
    {"role": "image_references", "value": "<maya sheet job id>"},
    {"role": "image_references", "value": "<jon sheet job id>"}
  ]
}
```
Both clips are independent (`extends: null`), so they render **in parallel**. Chaining a clip onto the previous
one (`video_extension`) costs 25 % more, runs one after the other, and is only for an uncut continuous movement.

---

## Step 4: the draft film → STOP 3

1. Download each clip and check it: duration within 0.5 s of the request, the right shape, and sound present. A
   clip that came back wrong is **left out and the user is told**. It is never silently re-rolled; only the user's
   own "make clip 2 again" pays for a remake.
2. **Safety look**, only for protected people: frames are checked for revealing clothes, intimacy or
   sexualised framing. A take that fails is left out.
3. **Join:** scale to the first clip's frame at 24 fps, level each clip's loudness, hard cuts, limit peaks. No
   music, no transitions, no titles.
4. Show it:
   ```
   Your draft film is ready: 29 s, 2 clips, 480p. About 112 credits so far.
   I checked each clip's length and shape and looked at still frames, but I can't hear it or see it move.
   Please watch for wrong words, a missing moment, a changed face or a broken body.
   ```
   > **Make the 1080p final (about 464 credits)** · Fix clips (tell me the numbers and what's wrong) · Keep this 480p film

Be honest about what was checked: never say the lip-sync or the words are right.

## Step 5: the final
Each kept draft is made again at 1080p from **the same request** with only `draft: false`, `draft_job_id` and
`resolution: "1080p"` changed. A change after the final remakes that clip's draft **and** its 1080p, quoted
together.

## Step 6: the edit (optional) and the close
- **Tighter cut** (free): cuts the generator's repeats and resets at each join and the run-on around lines.
- **Subtitles** (free): the speech as heard, burned in. Only when the user said yes.
- **Music** (paid): an instrumental score composed for the cut.
- **Persona OS adds:** the end card (product plate, "20% off your first order", brightside.co).

```
Done: The Receipt, 29 s, 1080p, 2 clips.
Clips: 1 at 0:00 the latte bill, 2 at 0:14 the Brightside cold brew.
Credits: about 576 (pictures 25, draft 87, 1080p 464).
To change a clip, tell me its number and what to change.
```

---

## What this means for building it on Persona OS (and Kie)

1. **The drama format needs one model above all:** Seedance 2.x **reference-to-video with native speech**
   (multiple image references + `generate_audio`), ideally with a cheap draft mode and a "final from draft".
   - On Higgsfield it is `seedance_2_5` `omni_reference`. The `seedance25/` client in this repo already calls
     Higgsfield's Seedance 2.5 reference-to-video endpoint (480p and 720p, `generate_audio`). It has no draft/final
     pair, so either use 480p for drafts and 720p for finals, or add the draft parameters if the API exposes them.
   - **On Kie: confirm a Seedance 2.x reference-to-video model with audio is listed.** If it is, drama runs
     entirely on Kie. If not, run drama clips through Higgsfield's API and keep Kie for everything else.
2. **Pictures map to Kie easily:** faces and outfits → `nano-banana-pro` or Seedream; sheets and locations →
   Seedream (v5 if listed) with references. Higgsfield's `soul_2` has no Kie equivalent; Seedream or Nano Banana
   Pro stand in.
3. **Drop for drama:** per-line TTS, lip-sync and start frames (`KIE.md` section 3 still applies to UGC and
   podcast, where one person speaks to camera, and to formats where we need exact voices).
4. **Keep from Higgsfield:**
   - the 4 stops;
   - the draft-then-final money model;
   - the price before every paid step, from live quotes;
   - "a remake only on the user's own words", with the earlier take kept;
   - the age and safety rules;
   - a check that refuses a prompt before it is sent (every line covered exactly once, speech windows, the
     voice card repeated word for word, no on-screen text).
