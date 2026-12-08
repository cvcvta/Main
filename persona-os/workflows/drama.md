# Drama: "A scene with real stakes"

**What it is:** a live-action scene with real actors, conflict and lip-synced dialogue. The product is the turn of the story.
**Pipeline:** `dialogue` · **Length:** 30/60/90 s · **Shots:** 6 to 12 · **Cast:** 2 to 4, no narrator

---

## Step 1 Brief analysis
Same as every format. **Check:** `angle` suits a conflict (usually `transformation` or `us_vs_them`).

## Step 2 Script
System: `prompts/02-script.md` plus:
```
Drama rules:
- One scene, or 2 to 3 short scenes, with a conflict visible in the first 3 seconds (an argument, a confession, a deadline).
- Structure: COLD OPEN conflict → ESCALATION → TURN (the product changes the situation) → RESOLUTION → product hero beat.
- Dialogue only. No narrator. Each line ≤ 14 words (≤ 6 s). Subtext over exposition; nobody explains the product like a salesperson.
- The product appears as a real object in the scene before the turn (set up, then pay off).
- End on an emotional release (laugh, relief, hug), then a 2 to 3 s product beat with no dialogue.
- Give every line a delivery note (e.g. "quiet, hurt", "deadpan").
```
**Expected (excerpt, 30 s):**
```
SCENE 1, small apartment kitchen, 6:40 am
[direction] MAYA (30s) stares at a banking app. JON (30s) walks in, keys in hand.
MAYA: "Two hundred and ten dollars. On coffee. In one month."      (quiet, stunned)
JON:  "That's... not all me."                                      (defensive)
MAYA: "Jon. There's a receipt from Tuesday. Two lattes. You were alone." (deadpan)
[direction] Jon freezes. Beat. He opens the fridge, takes out the Brightside bottle.
JON:  "Okay. New rule. I make yours. Every morning."               (sheepish)
[direction] He pours over ice, adds milk, hands it over. She sips. Long pause.
MAYA: "...Fine. You're forgiven. Partially."                       (trying not to smile)
[direction] Product beat: the bottle on the counter in morning sun, the two of them laughing out of focus behind it.
```
**Check:** conflict lands by 3 s. The product is set up before the turn. Total runs 28 to 33 s.

## Step 3 Storyboard
Additions:
```
- Coverage: 1 wide establishing shot, then singles and over-the-shoulders. One speaker per shot.
- Reaction shots (no lines) are allowed, 4 s, for the beat after a key line.
- Keep screen direction: Maya always frame-left facing right, Jon frame-right facing left (180° rule).
- One location plate per room. Note time of day for continuity of light.
```
**Check:** the 180° rule is written into every shot's action ("Maya on the left").

## Step 4 to 5 Cast and stills
- Characters: 2 face plates plus 3-panel sheets (see the UGC file for the plate and sheet prompt template).
  Replace "phone photo" realism with cinema realism. Example face plate:
```
Photorealistic portrait photograph. Chest-up, a 32-year-old woman, deep brown skin with natural texture,
close-cropped natural black hair, sharp cheekbones, dark brown eyes, small gold hoop earrings, rust-coloured
linen shirt. Facing camera, neutral expression. Plain 18% grey seamless background, flat shadowless light.
Real skin pores, no retouching.
```
- Location plate (5 paragraphs, no people):
```
Photorealistic live-action film still, 35mm lens, natural motivated light, shallow depth of field, subtle film grain.
A small lived-in apartment kitchen, white subway tiles, worn butcher-block counter, a window on the left wall.
Early morning: low warm sun through the window cuts a hard beam across the counter; the rest of the room is cool and soft.
Faint steam from a kettle, dust motes in the beam.
Eye-level, 35mm, counter in the foreground. No people.
```
- Product plate with the customer's photo (same template as UGC; "on the counter in a warm morning sunbeam").

**Gate 1 check:** both faces are clearly different people. The wardrobe is set. Kitchen light direction is noted (window frame-left).

## Step 6 Audio
1. Voice design per character: Maya "woman, early 30s, low warm voice, dry humour, measured pace";
   Jon "man, early 30s, light tenor, a bit flustered, quick".
2. TTS per line, passing the delivery note to the model as the style prompt. Keep word timestamps.
3. Leave a 0.3 s head and tail of silence on each line file.

**Check:** the emotion in each line matches its delivery note. Re-generate any line that sounds read rather than acted.

## Step 7 Shot prompts
**S3 (Maya single, lip-sync, 5 s)**: `@image1` Maya sheet, `@image2` Jon sheet (for the OTS shoulder), `@image3` kitchen plate, `@audio1` her line.
```
Photorealistic live-action film still, cinema camera, 35mm lens, natural motivated light, shallow depth of field,
subtle film grain, real skin texture, no retouching.
@image1 is Maya: keep her exact face, hair and rust linen shirt. @image2 is Jon: only his out-of-focus shoulder
and back of head, frame-right foreground. @image3 is the kitchen: window frame-left, morning sun.
First frame: over-the-shoulder medium close-up on Maya, frame-left facing right, phone in hand.
0-1 s: she looks up from the phone. 1-5 s: she says the line in @audio1, lips in sync, deadpan, one eyebrow up,
holding eye contact with Jon. Very slow push-in.
Warm hard sunbeam across her cheek, cool fill.
Audio: only the voice from @audio1, quiet kitchen room tone, no music.
No on-screen text, no subtitles, no watermark, no extra people, no extra fingers.
```
**S7 (product beat, 4 s, no dialogue)**: `@image1` product plate, `@image2` Maya, `@image3` Jon, `@image4` kitchen.
"First frame: the bottle sharp in the foreground on the counter in the sunbeam, Maya and Jon laughing softly out
of focus behind it… slow rack focus stays on the bottle. Audio: soft laughter, room tone, no music."

## Step 8 to 9 Render and QA
- Gate 2 on S1 (the wide). Check faces, light direction, film look.
- Drama QA extras: emotion matches the line; eyelines consistent across reverses.
- **Common failures and fixes:**
  - Both characters speak: add "Jon is silent, mouth closed".
  - Faces swap between shots: put the speaking character's sheet as `@image1`, and use max 4 refs.
  - Light flips sides: restate "window and sun frame-left" in every shot.

## Step 10 Cut
Cut on dialogue, using J-cuts and L-cuts (audio leads the picture by about 6 frames). Light piano score from
the reaction beat onward, ducked to −18 dB under dialogue. Captions: Cinema style, low.

## Done when
- [ ] conflict in 3 s  - [ ] same faces, consistent eyelines  - [ ] every line in sync  - [ ] product set up and paid off  - [ ] ends on emotion plus product
