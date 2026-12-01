# Ivy · films

Motion pieces for [Ivy](https://www.joinivy.ai), the business platform with an AI that does the work.

## "11:48 PM": the voice-led film (45 s)

**Watch:** [`film/final.mp4`](film/final.mp4) (master, 1920×1080, 30 fps, H.264 + AAC, 44.9 s, −14 LUFS) ·
[`film/final-web.mp4`](film/final-web.mp4) (light copy for the site and sharing) · stills in [`film/stills/`](film/stills/)

Cut to the client's own voice-over (recorded 18 November 2026) and built with the **motionmaxxing** skill: a capture of
the new joinivy.ai, PAGE, three ideas of different kinds, a storyboard ([`film/STORYBOARD.md`](film/STORYBOARD.md)), the build, and
the skill's scripted gates on the render ([`film/NOTE.md`](film/NOTE.md) quotes the numbers).

### The idea

It's 11:48 PM and the phone on the bed won't stop. The lock screen fills with six apps asking for something, then the card
statement: **$120/month** for all of them. Or worse, the business lives in a notes app: a brain dump that lands on
"Sarah: 3 sessions. did she pay??". Ivy's icon drops onto the home screen and the six apps and the note are drawn into it.

Then one real case, start to finish, in Ivy's own chat (rebuilt from the site's widget, at phone size):
"Who hasn't paid me?" → Sarah, $360, 9 days overdue. "Draft the invoice." → "Draft created: 3 × $120 = $360, due in 14 days."
"When a new client books, send my welcome packet and schedule an intro call." → she builds the workflow row by row,
"Draft ready for your approval", **one tap**, and the chips read "Invoice sent." and "Workflow on.". The room lights green.

The screen sleeps and wakes on the same 11:48 as the opening, empty this time but for one note from Ivy. The camera dives
into her icon, its green becomes the end card, and the name lands on the voice. The price, the trial and the URL are captions,
as directed in the recording.

### Beat sheet (the voice is the clock)

| Time | Voice | Picture |
| --- | --- | --- |
| 0.0 | "It's 11:48 PM and you're still doing admin," | Macro on the lock-screen clock, pulling back to a phone glowing on a duvet; the first notification rolls up |
| 3.6 | "over six apps, over $150 a month," | Notifications stack, one per app, the phone buzzing; a bank alert lands and the camera pushes into **$120/month** |
| 7.2 | "and you're left overpaying and still doing it all yourself." | Snap back to the whole phone; the stack overflows |
| 10.6 | "Or worse, your whole business lives in your memory and your notes app." | Hard cut: a white notes page floods the bedding with light; the list scrolls and lands on Sarah |
| 14.2 | "Ivy replaces all of it." | The note closes into its icon; seven badged icons; Ivy's icon drops in and draws them in |
| 17.8 | "And here's the best part, and nobody else has it." | A touch on the icon; the app opens out of it; Ivy's greeting; the composer |
| 21.2 | "Ivy does the work. Who hasn't paid me?" | The question is typed as it is said; Ivy answers with Sarah, $360 |
| 24.9 | "Draft the invoice." | The invoice draft, 3 × $120 = $360 |
| 27.0 | "When a new client books, send my welcome packet and schedule an intro call." | The ask is typed; sent |
| 31.7 | "She builds it, you tap approve." | The workflow builds row by row; one touch on Approve; "Invoice sent." "Workflow on." |
| 34.4 | "11:48 PM, nothing to do." | The screen sleeps and wakes on the same 11:48; one quiet note from Ivy |
| 37.4 | "Ivy, the AI that runs your back office." | The camera dives into her icon; the wordmark; the line lands word by word |
| 41.0 | (captions) | $8.99/week or $374.99/year · 14 days free, $0 today. · joinivy.ai |

### Against the brief

- **Platform, never OS;** no AI vendor named; no teams or seats; no social proof; no em or en dashes on screen (every visible text node is audited across the film).
- **One solo:** the viewer's own phone ("you" in the voice-over), a photographer's business; no team UI anywhere.
- **The stack:** HoneyBook, Calendly, Acuity, Mailchimp, Squarespace and DocuSign by name only, on generic tiles (no third-party marks). They are replaced, never connected, so no integration is implied. QuickBooks is left out: the site says Ivy exports to it, so it isn't "replaced".
- **The figure:** **$120/month** on screen, as asked. The voice-over says "over $150 a month"; the site's own table says $106+/month for five tools. It is one constant, `PRICE` in [`film/film.js`](film/film.js).
- **Ivy knows the business** (her greeting uses the site's line, and her answers come from the client's own invoices) and **nothing goes out without one tap**.
- **Price:** $8.99/week or $374.99/year. 14 days free, $0 today. joinivy.ai.

### How it's made

- **Voice:** [`tools/vo.py`](tools/vo.py) cuts the chosen takes from the raw recording (the second take of the middle section, the last tagline take; the price lines are captions, as directed), cleans and levels them; [`tools/vo_words.py`](tools/vo_words.py) times every word locally (faster-whisper large-v3, region by region) into [`film/vo.json`](film/vo.json). The picture reads its cue times from that file.
- **World:** a duvet built in numpy ([`tools/ground.py`](tools/ground.py)): folds, creases and weave lit by the phone screen (a grayscale light map tinted live by what is on screen) and a faint window light.
- **Phone and product UI:** iOS furniture at true proportions from the skill's `native-ui`; Ivy's chat rebuilt from the live site's widget styles (colours, radii and type read from its CSS). Every frame is a pure function of time ([`film/film.js`](film/film.js)).
- **Render:** [`tools/render.mjs`](tools/render.mjs) `--page film/index.html`: parallel Chromium pages, a 180° shutter that opens at the frame time (8 to 12 samples), grain and vignette; the skill's `render.mjs` for drafts. [`tools/render_film_chunks.sh`](tools/render_film_chunks.sh) renders in three chunks so a restart only costs the chunk in flight; the master is then encoded once at CRF 22 with the mix (57.9 MB, under GitHub's 100 MB limit).
- **Gates:** the skill's `look.py` (render, empty frames, end hold, audio) and `lint.mjs` (page chrome). Numbers in [`film/NOTE.md`](film/NOTE.md).
- **Sound:** [`tools/score.py`](tools/score.py) on the instruments in [`tools/synth.py`](tools/synth.py): the night's B minor bed and a haptic buzz per notification, silence before the turn, a soft D major groove from "Ivy does the work", one hit on Approve (Ivy's two notes, D then A), the room going quiet when the screen sleeps. The music breathes out for about 4 frames before the three structural cuts (into the note, the screen sleeping, into the name), so each lands on a sound; it ducks 9 dB under the voice; mastered to −14 LUFS.

### Rebuild

```bash
cd ivy
npm install
pip install numpy scipy soundfile pyloudnorm faster-whisper
tools/build_film.sh --workers 4 --crf 20   # voice, words, cues, score, render (3 chunks), master, web copy, stills -> film/final.mp4
```

### Changing things

- **The stack figure:** `PRICE` at the top of [`film/film.js`](film/film.js).
- **Notifications, the note, the asks:** `NOTIFS_A`, `NOTE_LINES` and `ASKS` in the same file.
- **Takes and pauses in the voice:** `PIECES` in [`tools/vo.py`](tools/vo.py); the picture follows the new word times.

## Earlier cut: the 30-second spot (music-led)

**Watch:** [`out/ivy-spot.mp4`](out/ivy-spot.mp4) (master, 30.0 s) · [`out/ivy-spot-web.mp4`](out/ivy-spot-web.mp4) ·
poster [`out/poster.jpg`](out/poster.jpg) · end card [`out/endcard.jpg`](out/endcard.jpg). Source in [`index.html`](index.html) and [`src/`](src/).

### The idea (30 s)

One night in a one-person business, fixed in 30 seconds. It's paced so every line can be read.

It's 11:48 PM for Maya Reyes, a portrait photographer who works alone. The spot opens on the time
and her name, centred like a title card, before they settle into the corners of the frame. Seven
apps land one per eighth note in cold greys, and a single stitched thread laces them together while the monthly bill
rolls up. The thread pulls taut, **$138/mo** slams in, and the clock time-lapses past 1 AM. Then a
line of Ivy green cuts the night in two, the halves fall away, and the IVY wordmark is behind them.

The camera runs down the sidebar one module per tick, then pulls back to the whole platform on
desktop and iPhone. The UI is dark with Ivy-green light, styled after the homepage's Ivy widget. The
hero moment plays like a product close-up:

1. Maya types her ask.
2. Ivy highlights the three things she heard and turns them into a plan built from Maya's own
   Contracts and Bookings.
3. One tap approves it.
4. The automation flies into the sidebar under Marketing and switches on.

To close, the window collapses into the real app icon and the camera flies through it into the
icon's green. The icon's own wordmark rides out as the lockup, followed by the homepage's chip, the
line with "does" lit green, and the offer.

### Cue sheet (96 BPM, 12 bars = exactly 30.0 s)

| Time | Beat | Picture | Sound |
| --- | --- | --- | --- |
| 0.00 | 0 | Up from black. "11:48 PM" rises in at centre; "Maya Reyes, portrait photographer" opens out beneath it | Clock tick-tock, a soft low B minor chord |
| 1.25 | 2 | The title settles into the corners; the time becomes the clock pill | Air, left and right; a soft tock |
| 1.88 | 3 | Seven apps land, one per eighth; one thread stitches them; the monthly total rolls | A different ping per app, the thread zips card to card |
| 4.06 | 6.5 | The thread pulls taut | String twang |
| 4.38 | 7 | **$138/mo** slams to centre, apps pushed back out of focus | Reverse swell, impact |
| 5.00 | 8 | "Plus hours of admin at night." | Type ticks, a heartbeat |
| 5.63 | 9 | The clock time-lapses to 1:12 AM | Ratcheting ticks |
| 6.88 | 11 | Ivy-green light draws across the frame | Laser shing, left to right |
| 7.50 | 12 | The night splits along the light; IVY behind it | Crack, glass shimmer, the D major groove drops |
| 8.13 | 13 | "One platform." as the camera runs down the sidebar | Bell chord, then one tick per menu item, up the scale |
| 9.69 | 15.5 | Pull back: the whole workspace; the iPhone slides in | Whoosh, phone swoosh |
| 11.88 | 19 | Push into the composer. "Just ask Ivy." | Whoosh |
| 12.81 | 20.5 | Maya types the ask | Laptop keys |
| 16.09 | 25.75 | Sent. Ivy highlights three phrases | Send pop, sparkle |
| 16.72 | 26.75 | The plan builds row by row as the phrases fly in; chips show her Contracts and Bookings. "She already knows your business." | Rising plucks |
| 19.06 | 30.5 | The finger comes in. "One tap to approve." | The groove holds its breath, riser |
| 20.00 | 32 | One tap: **Approved** | Button tock, Ivy's two-note motif (D to A), crash |
| 20.63 | 33 | The automation flies to the sidebar | Whoosh, right to left |
| 21.56 | 34.5 | It lands under **Marketing** | Thunk |
| 21.88 | 35 | It switches on, and holds | Toggle click |
| 23.44 | 37.5 | The window collapses into the app icon | Riser, low-pass closes on the groove |
| 24.38 | 39 | The icon lands and breathes for a beat | Bloop, a beat of air |
| 25.00 | 40 | The camera flies through the icon; its wordmark rides out | Whoosh |
| 25.63 | 41 | "ALL-IN-ONE, FOR SOLOPRENEURS" | Impact, Gmaj9 bloom |
| 25.78 | 41.25 | "The business platform with an AI that does the work." | A note per word |
| 26.88 | 43 | $8.99/week or $374.99/year | Keys |
| 27.50 | 44 | 14 days free, $0 today. | Home to Dmaj9, the motif again |
| 27.81 | 44.5 | joinivy.ai, held to the end | Tail to 30.0 |

### Against the brief

- **Platform:** the word is "platform" throughout, never "OS".
- **Cast:** one solo, Maya Reyes, portrait photographer. There's one avatar and no team or seat UI anywhere.
- **Problem:** HoneyBook, Calendly, Acuity, QuickBooks, Mailchimp, Squarespace and DocuSign, at **$138/mo** (the site's figure), plus hours of admin at night. Apps appear by name and category only, with no third-party logos.
- **Solution:** one workspace with Clients, Bookings, Invoices, Contracts, Messages, Marketing and Website, plus the iPhone app.
- **Ivy:** lives inside the workspace, already knows the business (she pulls the Welcome Packet from Contracts and the 15-minute intro call from Bookings), and does the task when asked.
- **One-tap approval:** shown on the plan ("Nothing goes out without your OK.") and in the tap itself.
- **Hero moment:** the exact prompt, Ivy's summary, Approve, and the automation appearing under Marketing.
- **Never list:**
  - No AI vendor is named.
  - No zero-fee claim. "$0 today" appears only as the trial line, and the stack counter never visibly reads $0.
  - No teams or seats.
  - The stack is cut away and replaced, never connected, so no DocuSign or QuickBooks integration is implied.
  - No social proof.
  - No em dashes on screen. Every text node in the DOM is checked.
- **Price:** $8.99/week or $374.99/year. 14 days free, $0 today.

### Brand

- **Logo and icon:** the official files are in [`assets/brand/`](assets/brand/). The logo is drawn as an alpha mask, cropped to its glyphs, so the one white file works in any colour on any background. The app icon is measured (field colour and where the wordmark sits in it), which lets the window collapse into an exact rebuild of it that hands off to the end-card lockup.
- **Colour:** the official palette is #012B24, #004225, #7F8C8D, #ECF0F1 and #151515. The bright accent green (`leaf`, #45BF7C) was matched by eye to the homepage's headline highlight and buttons; swap in the exact value if you have it. All tones live in `PALETTE` in [`src/config.js`](src/config.js), and `assets/brand/brand.json` can override any of them.
- **Voice:** Ivy is "she", and the composer says "Ask Ivy anything…", both as on the homepage.
- **Type:** the brief asks for Neue Haas Grotesk, or Helvetica Neue if unlicensed. Neither ships with this machine, so the UI and copy are set in **Aileron** (CC0), a Helvetica-lineage grotesk with a full weight range. To switch, put licensed NHG Display files in [`assets/fonts/`](assets/fonts/) and point the five `@font-face` rules at the top of [`src/style.css`](src/style.css) at them.

### How it's made

- **Picture:** [`index.html`](index.html) and [`src/`](src/). Every frame is a pure function of time (`window.seek(t)`), built in DOM, SVG and CSS.
  - The Ivy workspace is a real laid-out UI in a 2.5D camera. It gets a 3D tilt only on the wide shot; close-ups stay 2D so the type rasterizes crisp.
  - The night is built twice and clipped along the cut, so the split slices through the type.
  - The layout tree is rebuilt every frame, so each frame is independent of render order. This avoids a Chromium paint-cache issue with positioned children inside animated clips.
- **Render:** [`tools/render.mjs`](tools/render.mjs) steps headless Chromium frame by frame across parallel pages.
  - Motion blur is real: 6 to 16 sub-frames per frame, averaged with a 180° shutter.
  - Grain, vignette and a touch of lateral chromatic aberration on the hits are applied in the same pass.
  - Frames pipe straight into x264.
- **Sound:** [`tools/soundtrack.py`](tools/soundtrack.py) synthesizes the score and every effect in numpy. There are no samples.
  - The night is a B minor drone and clock. The groove is a laid-back D major at 96 BPM: kick on 1, the and-of-2 and the and-of-3, clap on 2 and 4, lightly swung sixteenths, e-piano stabs, a marimba arp and a sub bass. Its harmony moves a bar at a time, following the picture's cue windows.
  - Every UI hit is placed from the same cue sheet as the picture ([`tools/cues.mjs`](tools/cues.mjs) exports it) and panned to where it happens on screen.
  - Mastered to −14 LUFS with a −1.2 dBFS ceiling.

### Rebuild

Requires Node 22+, Python 3.10+, ffmpeg, and Chromium via Playwright.

```bash
cd ivy
npm install
pip install numpy scipy soundfile pyloudnorm
tools/build.sh            # cues, soundtrack, render, mux, stills -> out/ivy-spot.mp4 + ivy-spot-web.mp4
```

Useful while iterating:

```bash
node tools/render.mjs --stills 7.8,20.4             # PNG stills to build/stills/
node tools/render.mjs --sheet 0.5                   # contact sheet of the whole spot
node tools/render.mjs --noblur --fast --out out/preview.mp4   # quick preview, no motion blur
```

### Changing things

Everything editorial lives in [`src/config.js`](src/config.js):

- **Copy, price and captions:** `COPY`.
- **Cast:** `OWNER`.
- **The stack:** `STACK`, with names, categories and positions.
- **Timing:** `T`, the beat map. `BPM` and `BARS` set the length, and the soundtrack follows.
