# One camera, one world

The brief: keep the layouts and the design of "One hire" (`../mm`) and "Mo is the o" (`../mm2`), and redo the motion so it is
smooth, has depth, and feels like a camera in a 3D space.

## What changed

- **One continuous camera.** Every scene keeps its layout but sits at its own place in one world. The camera flies from one to the
  next; there are no cuts, wipes or scene fades. During a hold it keeps a slow orbit, so nothing freezes.
- **Things have a place in depth.** Words fall from near the lens onto the page as they are spoken. Letters, cards, tiles and rings
  have thickness and cast soft shadows that tighten as they land.
- **The lens behaves like a lens.** What is near or far goes soft, fast moves blur along their path, and both come from averaging 20
  full renders of each frame. The film runs at 60 frames a second.
- **Moves overlap.** Position, turn and tilt start and finish at different times, and a new move blends into the last one.
- **Objects carry the story across.** "Book now" flips into the first booked job; "Hire Mo" flips into the address bar; the search
  lens becomes the logo's sparkle; Mo flies ahead of the camera into the next scene.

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
