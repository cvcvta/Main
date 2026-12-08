# Pitch-video template

Turns the Canyon Air pitch video into a template you can reuse for any brand.
Every brand keeps the same tone and structure, and gets its own clips.

## How it works

| File | What it is |
|---|---|
| `TONE.md` | How the script reads and the voice sounds: the devil on your shoulder giving a Super Bowl speech. Read before writing a line |
| `script_template.md` | The full voiceover, with `{{fields}}` for the brand, `{{slot:...}}` where a clip goes, and Fish Audio delivery tags |
| `library/clips.yaml` | 23 clip slots, each with 3–6 interchangeable picks (clip, YouTube search, caption, sound effect) |
| `brands/*.yaml` | One file per brand: name, offer, towns, competitors, tone settings |
| `build.py` | Fills the template for one brand and picks its clips |
| `out/<brand>/script.md` | The brand's finished script with every clip cue inline |
| `out/<brand>/cue_sheet.csv` | The same cues as a spreadsheet for the editor |
| `out/<brand>/vo.txt` | The voiceover text by section, with delivery tags, ready for Fish Audio |
| `samples/` | Test reads of sections 02–03 in the house voice (v3 is the target) |
| `library/registry.json` | Which clips each brand got, so new brands get different ones |

## Make a video for a new brand

1. Copy `brands/canyon-air.yaml` to `brands/<new-brand>.yaml` and fill it in.
2. Run:

   ```bash
   python3 build.py brands/<new-brand>.yaml
   ```

3. Fix any tone warnings it prints (hedge words, long sentences, shouty
   delivery tags).
4. Render `out/<new-brand>/vo.txt` with Fish Audio: voice
   `2a43b7f8098e45fc94bde2ff4170530c`, model `s3-pro`, speed 1.05. Send one
   section per call, starting with the direction that's active there. Hand
   `cue_sheet.csv` to the editor.

Building the same brand again keeps its clips. To get a fresh set:

```bash
python3 build.py brands/<new-brand>.yaml --reroll
```

## Brand settings that change the clips

- `explicit: false` swaps the swearing for clean wording and skips clips
  tagged `explicit`.
- `avoid_tags: [politics, violence]` skips clips with those tags (for example
  Trump's "You're fired" or the McGregor knockout).
- `pins:` forces a pick, e.g. `thread: fight_mcgregor`.

## The hero thread

One icon runs through the landing-page section and comes back at the end. It
gives each brand's video its own feel:

| Thread | Setup | Payoff | Callback |
|---|---|---|---|
| `fight_mcgregor` | "Conor McGregor with no left hook" + Aldo KO | "Surprise, surprise, the king is back" | "We're here to take over" |
| `kitchen_ramsay` | "Ramsay serving the Wellington on the floor" | "Finally, some good food" | "Shut it down!" |
| `hoops_jordan` | "Jordan in the air, somebody stole the rim" | The Shrug | "And I took that personally" |
| `launch_spacex` | "A rocket with nowhere to land" + booster explosions | Falcon Heavy double landing | Apollo 11 liftoff |
| `football_original` | "Pro Bowl QB, no receivers" | Odell's one-handed catch | Ray Lewis pregame dance |

Each thread also notes which slide to swap (the football-field slide becomes an
octagon, a kitchen pass, an empty court…).

## How clips are picked

For each slot, the builder:

1. drops picks the brand excludes (`explicit`, `avoid_tags`);
2. drops picks from a film or show already used elsewhere in this video;
3. takes the pick the fewest other brands have used, with ties broken by a
   hash of the brand name, so results repeat.

With 3–6 picks per slot, the first three or four brands come out with almost
no clips in common. After that, add more picks to `clips.yaml` to keep them
apart. The builder prints how many slots a brand shares with each other brand.

## Adding clips

Add a variant under any slot in `library/clips.yaml`. If the clip needs
different wording (like McGregor replacing the football line), give it a `vo:`
line. Otherwise it plays over the template's default line. See the comment at
the top of that file for every field.

## House style for the edit

Taken from the original cut: each clip sits on a rounded card with one big
white word on it, runs 1–3 seconds, then hard-cuts back to the slides. Aim for
a clip every 30–45 seconds, and never put one over a slide that carries numbers.

## Wizard prototype

`workflow/` is the clickable prototype of the website wizard (published as the
Pitch Studio Wizard artifact). Each step has a "How it works" panel with the
build spec. `workflow/house.mp4` is not in git; rebuild it from the original
Canyon Air cut:

```bash
ffmpeg -i canyon-air-original.mp4 -vf scale=540:960 -c:v libx264 -preset slow -crf 30 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 64k -ac 1 workflow/house.mp4
```
