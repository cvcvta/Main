# One camera, one world

The brief: keep the layouts and the design of "One hire" (`../mm`) and "Mo is the o" (`../mm2`), and redo the motion so it is
smooth, has depth, and feels like a camera in a 3D space.

## What changed

- **One continuous camera.** Every scene keeps its layout but sits at its own place in one world. The camera flies from one to the
  next; there are no cuts, wipes or scene fades. During a hold it keeps a slow orbit, so nothing freezes.
- **Things have a place in depth.** Words fall from near the lens onto the page as they are spoken. Letters, cards, tiles and rings
  have thickness and cast soft shadows that tighten as they land.
- **The lens behaves like a lens.** What is near or far goes soft, fast moves blur along their path. See "The second pass" for how much.
- **Moves overlap.** Position, turn and tilt start and finish at different times, and a new move blends into the last one.
- **Objects carry the story across.** "Book now" flips into the first booked job; "Hire Mo" flips into the address bar; the search
  lens becomes the logo's sparkle; Mo flies ahead of the camera into the next scene.

## The second pass: motion blur and attack

The first version was "too smooth". Two causes: at 60 frames a second the shutter was open for 1/120 s, so even fast moves stayed
crisp, and every camera move used the same gentle ease, so it floated.

- **A film exposure.** 30 frames a second with the shutter open for 1/48 s: two and a half times longer than before. The blur is
  the real path of the camera and of every object, not a filter: a frame averages 18 full renders, and up to 64 when things move fast.
- **A sharper attack.** Camera moves cover most of the distance in about a third of their time and then settle.
- **Landings have weight.** The camera takes a small knock when something lands or is pressed, and recovers in about half a second.
- **Edited in Tesseract.** `edit.py` builds a Tesseract project with the picture, the voice and the sound cues on their own layers and
  a limiter on the master, and exports the reel. The 3D picture itself still comes from `stage.js`. Tesseract's own footage motion
  blur was tried on the old picture: it guesses the motion from the pixels, and left the text ragged.

## What stayed

Copy, layouts, colours, type, Mo, the paced voiceover, the paper-white ground, the four-second URL and click ending, no music.

## Illustrative content

The invoice, the ad, "Your HVAC Co.", the job names and the counts are examples, not PersonaOS customer data.

## Checks

`node check.mjs <film>.html` measures the film itself. Speeds are world units a frame (the frame is 1080 wide).

| | Mo is the o | One hire |
|---|---|---|
| Caption words out of frame while spoken | none | "below", as the camera dives after it |
| Fastest camera move | 87 | 76 |
| Largest change of acceleration from frame to frame | 1.2 | 1.2 |
| Camera stops dead before the end hold | never | for 3 frames, before the click |

Checked on the exported files:

| | Mo is the o | One hire |
|---|---|---|
| Size, rate, length | 1080 × 1920, 60 fps, 1,656 frames (27.6 s) | 1080 × 1920, 60 fps, 1,938 frames (32.3 s) |
| Loudness, true peak | −13.8 LUFS, −1.4 dBTP | −13.8 LUFS, −1.5 dBTP |
| Joins between rendered sections (every 4 s) | no jump seen | no jump seen |

"Click the link below" never holds as a full line in "One hire": each word can be read as it is spoken, then the camera leaves.
The mix was measured, not listened to.
