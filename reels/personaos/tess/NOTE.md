# PersonaOS reels, built natively in Tesseract

`one-hire.mp4` (32.3 s) and `mo-is-the-o.mp4` (27.6 s). 1080 x 1920, 24 fps, voiceover and sound cues, no music.

**Why a rebuild.** The versions in `../cam` flew one camera along computed curves; with or without motion blur that reads as a robot arm.
Here the frame holds still with a slight hand-held sway, and things move because something happens to them: Mo knocks the invoice off the
page, heads his own name out of frame, tips the ad card when he lands on it, sits on "raise" until it gives up. Scenes change on a hit or a hard cut.

**How the moves are made.** Few keys, placed by hand on frames: wind-up, a fast hit (2 to 5 frames), overshoot, an uneven settle.
Thrown things follow a ballistic arc, the badge is a damped pendulum, eyes dart in held steps. 24 fps with a 200 degree shutter.

**Rebuild.** `./build.sh one-hire` or `./build.sh mo-is-the-o` (about 4 min each on 4 cores). It writes `out/<film>.tsrct`, a normal Tesseract project with
every word, card and tile as an editable layer, and exports the mp4. Needs `tsrct`, ffmpeg, Python with Pillow and numpy, the Inter OTFs, and Node with Playwright only if `assets/` icons are missing.

| file | |
|---|---|
| `ts.py` | writes Tesseract layers, keys, audio and the master limiter |
| `kit.py` | what both films share: the hand-held frame, knocks, words, throws, Mo, cards, cursor |
| `one_hire.py`, `mo_is_the_o.py` | the films, scene by scene |

Word times come from `../mm/vo-words.js`; the voice and cue synths from `../cam/audio.py`. The ad, invoice, calendar and idea texts are illustrative.
Tesseract: https://github.com/mirage-hq/Tesseract
