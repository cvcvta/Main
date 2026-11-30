# Topic variants: doctor visit and new babysitter (9:16, 1080x1920)

Both are built on the v5 cut, with the **updated app UI** from the Nov 18, 2026 screen recording and feature guide, and the **free-tablet ending**.

| file | length | voice |
|---|---|---|
| doctor/final_9x16_doctor.mp4 | 124.0 s | Linda (ElevenLabs), take A |
| babysitter/final_9x16_babysitter.mp4 | 122.9 s | Linda (ElevenLabs), take A |

## Script changes
- The opening and outcome lines follow your two scripts.
- The ending changed from "Make a free account... Try it free for 7 days" to **"Make it their story. Puzzle Piece. Sign up today, and get a free tablet."**
- The middle is the v5 script, word for word. The animation is retimed to each new read with a word-level map (`source/an_*.json`).

## What's new on screen
- **Opening:** the third "attempt" icon is a heartbeat for the doctor version and lunch for the babysitter version. The babysitter version also uses a photo icon instead of a video icon.
- **Headlines:** "The nurse called his name. / He wouldn't get up." for the doctor, and "I reached for my keys. / He wouldn't let go." for the babysitter.
- **Overwhelm beat:** the sensory words float around Ryan (crinkly paper / cold metal / a stranger's hands; a new face / a different routine / Mom walking out the door). The beat is now amber instead of fire-alarm red.
- **Story art:** one new illustration per topic. It replaces the fire-drill hallway in the "Telling isn't showing" blur, the reader, the library card, the night card and the outcome shot. The illustrations were generated with Nano Banana 2 from Ryan's character reference and the existing fire-drill art for style. They are illustrative, not app captures.
- **Updated app UI:**
  - The Add a family member form has the photo circle, Name, Relationship and Age/Height.
  - Make your own story shows "What's on Ryan's mind?" with Start talking / Type instead.
  - The art-style and theme screens are new.
  - The library is the new Home: logo, search, Characters row, All / New / Favorites, story cards with dates, and the yellow wand.
- **End card:** the v1-style ending (puzzle mark, PuzzlePiece wordmark, green pill, seven dots), with "Sign up today and get a free tablet".

## Please confirm
- **"No photo? You can just describe them."** The new Add a family member screen has no describe-them option. The VO still says it and the ad still shows a description box, so please confirm the feature still exists or tell me to cut the line.
- **Topic picker:** it still shows the Social filter (Asking for Help, Being Wrong), because the VO names those two moments.
- **Cast screen:** it keeps the earlier capture, because the new one shows a different boy as Ryan and a "Going Swimming" topic.
- **"At his school, with his class and his teacher":** this line is unchanged from v5, but it now sits in a doctor-visit story.

## Checks (look.py)
- doctor: G0 PASS (124.00 s, audio present), G2 PASS, G3 PASS (end hold 1.13 s). Loudness -16.1 LUFS.
- babysitter: G0 PASS (122.88 s, audio present), G2 PASS, G3 PASS (end hold 1.33 s). Loudness -16.2 LUFS.
- To render faster, the in-page film grain was switched off and an equivalent subtle grain was added in ffmpeg (noise c0s=5).
