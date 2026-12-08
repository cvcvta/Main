# AI UGC: "One creator, phone-shot"

**What it is:** one real-looking creator talks to their own phone about the product, like an organic review.
**Pipeline:** `ugc` · **Length:** 15/30/60 s · **Shots:** 4 to 6 · **Cast:** 1 creator (user picks 1 of 4)
**Build first.** It has one character, one location and no music, so it exercises every step with the fewest variables.

---

## Step 1 Brief analysis
System: `prompts/01-brief.md`. User message:
```json
{"brief": "UGC ad for our cold brew concentrate. Woman 25-35, busy mornings, stops buying $7 lattes. Mention 20% off first order.",
 "length_s": 30, "format": "ugc"}
```
**Check:** `angle` = `problem_solution` or `transformation`. `must_say` includes the 20 % offer. `is_script` = false.

## Step 2 Script
System: `prompts/02-script.md` plus this UGC block:
```
UGC rules:
- One speaker: "creator". First person, talking to her phone like a friend. Light fillers ("okay so", "honestly").
- 4-beat shape: HOOK (0-3 s) → PROBLEM (3-10 s) → DISCOVERY + DEMO (10-22 s) → PROOF + CTA (22-30 s).
- The hook is a pattern interrupt said mid-action, e.g. holding up a receipt or the bottle.
- Direction lines describe what she does with the phone and product. Camera changes are her actions
  ("props phone against the kettle", "flips to back camera").
- She touches or pours the product in at least 2 beats. The product name is said exactly once or twice.
- No claims about health or energy beyond "tastes like café coffee". No price claims except the given offer.
```
**Expected output (excerpt):**
```
[direction] Car, parked. She holds up a coffee-shop receipt to the camera.
creator: "Okay, I spent two hundred and ten dollars on iced lattes last month. I counted."      (~4 s)
creator: "Every morning, seven bucks, and I'm still late."                                          (~3 s)
[direction] Kitchen. Phone propped against the kettle. She holds the Brightside bottle.
creator: "So I tried this. Brightside cold brew concentrate. One part this, two parts milk, ice."  (~5 s)
[direction] She pours over ice, stirs with a straw, sips.
creator: "Honestly? Tastes like the café one. It's like sixty cents a cup."                       (~4 s)
creator: "They're doing twenty percent off your first order. Link's below. Your wallet will thank you." (~5 s)
```
**Check:** total is 28 to 33 s. Every line is under 6 s (lip-sync is more stable on short lines). It sounds
like a person, not an ad. It includes the offer.

## Step 3 Storyboard
System: `prompts/03-storyboard.md`. UGC additions:
```
- One shot per spoken line, or two short lines if they are in the same place. 4 to 7 s each.
- Framings: selfie MCU/CU only, with one back-camera insert of the pour (no lip-sync).
- Locations: max 2 (e.g. car + kitchen). Same outfit throughout.
```
**Expected:** 6 shots: S1 car receipt (lip-sync L1), S2 car (L2), S3 kitchen holding bottle (L3), S4 pour insert
(back camera, no face, lip-sync none, plays under L3/L4 VO), S5 sip + line (L4), S6 CTA (L5).
**Check:** no line split across shots. The product is visible in S3 to S6.

## Step 4 Cast design
System: `prompts/04-cast.md`. UGC: produce **4 creator options** (`creator_options`) that differ in age within
the range, ethnicity, hair and vibe, plus 2 location plates.
**Expected face plate prompt (option A):**
```
Shot on an iPhone front camera, vertical, handheld selfie framing, slight wide-angle distortion, auto exposure,
natural home lighting, real unretouched skin, everyday clothes, lived-in background.
Chest-up portrait of a 29-year-old woman, warm olive skin with visible pores and a few faint freckles,
dark brown shoulder-length hair in a loose claw clip with strands falling out, brown eyes, no makeup except
lip balm, oversized grey crewneck sweatshirt. Facing camera, neutral relaxed expression. Plain 18% grey
seamless background, flat even shadowless light. Photograph, not a render.
```
> For face plates, swap the UGC style lock for flat grey studio light. Keep only the realism words
> ("real unretouched skin, photograph"). UGC lighting goes in the shots, not the plate.

## Step 5 Cast stills
1. Generate the 4 face plates (1 image each, 3:4). Show them to the user and let them pick 1. **This is the UGC "pick a creator" step.**
2. Sheet (attach the chosen plate):
```
Using the reference image, keep this exact face, hair and skin. Three panels side by side on plain 18% grey,
flat shadowless light: (1) full body front, standing relaxed, (2) full body back, (3) tight face close-up.
Wardrobe: oversized grey crewneck sweatshirt, black leggings, white socks. Same person in all panels.
Photograph, real skin texture.
```
3. Location plates (no people):
   - `loc_car`: "Driver's seat view of a parked compact car interior in daylight, beige fabric seats, phone-camera
     wide lens, a coffee cup in the holder, soft overcast light through the windscreen, slightly cluttered. No people."
   - `loc_kitchen`: "Small apartment kitchen counter in morning light, white tiles, electric kettle, a glass of ice,
     a plant, lived-in clutter, shot from counter height with a phone camera. No people."
4. Product plate (attach `product.jpg`):
```
Using the reference photo, keep the exact bottle shape, amber glass colour and label. Matte black label with
white serif text reading exactly "BRIGHTSIDE", "COLD BREW CONCENTRATE", "32 FL OZ". The bottle stands on the
kitchen counter in soft morning light, phone-camera look. Label facing camera, fully legible.
```
**Gate 1 check:** the face looks like a real photo, not a model shoot. The sheet face matches the plate. The label text is exactly right (re-roll if any letter is wrong).

## Step 6 Audio
1. Voice design (ElevenLabs): `"Woman, late 20s, American, casual and warm, slightly fast, talking to a friend
   on her phone, natural, not salesy."` Save the voice and store its `voice_id` on the character.
2. Generate TTS **per line** (not the whole script) and keep the word timestamps. Settings: stability about 0.4,
   style about 0.3 (more natural variation).
3. Post-process each line: phone-mic EQ (high-pass 150 Hz, small boost at 3 kHz) and light room tone.
   Use the processed file as the Seedance `audio_urls` input.

**Check:** play every line. Product name pronounced right; if not, respell it ("Bright-side") and regenerate that line.

## Step 7 Shot prompts
**S1 (lip-sync, 5 s)**: refs `@image1` = creator sheet, `@image2` = car plate, `@audio1` = L1.
```
Shot on an iPhone front camera, vertical, handheld selfie framing, slight wide-angle distortion, auto exposure,
natural light, real unretouched skin. @image1 is the creator: keep her exact face, hair and grey sweatshirt.
@image2 is the car interior: she sits in the driver's seat.
First frame: selfie at arm's length, medium close-up, she holds a long coffee-shop receipt up beside her face.
0-2 s: she shakes the receipt at the camera, eyebrows up. 2-5 s: she drops it to her lap and leans in.
She says the line in @audio1, lips in sync, natural pauses, slightly exasperated, half laughing.
Slight handheld wobble from her arm, overcast daylight through the windscreen.
Audio: only the voice from @audio1, light car interior room tone, no music.
No on-screen text, no subtitles, no watermark, no other people, no extra fingers.
```
**S4 (insert, 4 s, no lip-sync)**: refs `@image1` = product plate, `@image2` = kitchen plate.
```
Shot on an iPhone back camera, vertical, handheld, natural morning light. @image1 is the Brightside bottle:
keep its exact shape, amber glass and label text "BRIGHTSIDE", "COLD BREW CONCENTRATE".
@image2 is the kitchen counter. First frame: close-up of a glass full of ice, bottle beside it, label to camera.
0-2 s: a hand tilts the bottle and pours dark coffee over the ice. 2-4 s: milk swirls in and clouds the coffee.
Audio: ice clinking and pouring, no speech, no music. No on-screen text, no watermark.
```

## Step 8 to 9 Render and QA
- Render S1 only, then **Gate 2**. Check lip-sync, face, and whether it looks like a phone video.
- UGC QA extras: "looks like a real phone video, not a commercial" and "label readable at least once".
- **Common failures and fixes:**
  - Looks too polished: add "slightly underexposed, phone noise in shadows, no cinematic lighting".
  - Mouth drifts at the end of the clip: the clip is longer than the line. Set `duration` = line + 0.5 s.
  - A second person appears: add "she is alone in the car".

## Step 10 Cut
Hard jump cuts, no transitions. No music. Captions: Bold style, middle position, word-by-word highlight.
Optional hook overlay on S1: "I counted." Loudness −14 LUFS.

## Done when
- [ ] Same face in every shot  - [ ] lips in sync on every spoken shot  - [ ] label legible at least once
- [ ] feels like a phone video  - [ ] says the offer  - [ ] 28 to 33 s
