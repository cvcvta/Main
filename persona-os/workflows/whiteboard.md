# Whiteboard: "Marker explainer"

**What it is:** a narrated explainer, drawn live in marker on a whiteboard by a hand.
**Pipeline:** `voiceover` · **Length:** 30/60/90 s · **Shots:** 6 to 12 · **Cast:** 0 to 2 stick or sketch characters + narrator
Uses the voiceover pipeline (see `clay.md` → "How the voiceover pipeline differs").
**This is the one format where text on screen is allowed** (`allow_text: true`), so text is QA'd for exact spelling.

---

## Step 2 Script: Whiteboard block
```
Whiteboard rules:
- Explainer logic: QUESTION → why it happens (simple cause) → the math or comparison → the product as the fix → CTA.
- Each VO sentence pairs with one drawing. Specify the drawing in a direction line.
- Handwritten words on the board: max 3 words per drawing, all caps, simple words. List them exactly.
- Numbers make whiteboards work: "$7 × 30 days = $210".
```
**Example drawing direction:** `[draw] a stick figure holding a cup; arrow to "$7"; "× 30" ; "= $210" circled in red.`

## Step 3 Storyboard
One drawing per shot, 4 to 7 s. Each shot is **the drawing appearing**. The previous drawing is either
erased, or the camera slides to fresh board space.

## Step 5 Stills
Style lock:
```
Hand-drawn black and coloured marker on a clean white board, a hand holding a marker draws the lines in real
time, simple confident strokes, light paper-white background, slight marker bleed.
```
- Instead of character plates, make **one finished drawing per shot** as an image (this is the end frame).
  Video models draw much more accurately when they animate *toward* a known final image.
- Product: a marker sketch of the bottle, plus the real product photo for the final pop-in.

Example end-frame image prompt:
```
[style lock] A finished whiteboard drawing: a simple stick figure holding a coffee cup on the left, a red arrow
pointing right to the handwritten text "$7 × 30" and below it "= $210" circled twice in red marker.
Text spelled exactly. White board fills the frame, no hand visible.
```

## Step 6 Audio
Narrator: "friendly American man, 30s, clear, teacher energy, slightly upbeat". Whole VO in one take. Re-time the shots.

## Step 7 Example (6 s)
Pass the end-frame image as `@image1` (if your Seedance route supports a last frame, use it; otherwise describe it as the target).
```
[style lock] @image1 is the finished drawing this shot must end on, exactly.
First frame: the same white board, empty, a right hand holding a black marker enters from frame-right.
0-2 s: the hand quickly draws the stick figure with the cup. 2-4 s: it switches to a red marker and draws the arrow,
then writes "$7 × 30". 4-6 s: it writes "= $210" and circles it twice. The final frame matches @image1.
Locked-off camera, straight-on. Audio: marker squeak sounds, no speech, no music.
No other text, no watermark, text spelled exactly as shown.
```
**Common failures:**
- Garbled handwriting: keep it to ≤ 3 words. If it still fails, render the drawing without text and add the
  words as an animated "handwriting" overlay in the cut (reliable fallback).
- The hand covers the drawing at the end: add "hand exits frame-right in the last second".

## Step 10 Cut
VO on top, light bed, marker squeaks. Captions: Clean, low (or none, since the board already has words). End: real product photo pops onto the board + CTA.

## Done when
- [ ] every handwritten word spelled right  - [ ] drawing timed to the VO line  - [ ] clear logic chain  - [ ] product sketch → real product reveal
