# NOTE · Ivy "11:48 PM"

What was made, why, what is real, and what the scripts measured. Written per the motionmaxxing skill; the film is not certified as good here, only described.

## The one idea, and why

A UI documentary of one night on the viewer's own phone, bookended by the same 11:48 lock screen. It opens full of six apps' demands and their bill and closes empty but for one note from Ivy. In between, one real case is followed from the question to the tap: Sarah's unpaid sessions are found, invoiced, and a new-client workflow is built and approved.

Why this one: it is made of Ivy's own material (the site's chat widget, its approval chips, its own example sentence "3 × $120 = $360, due in 14 days"), it performs the claim instead of captioning it, and its ending is the brand's promise made visible: the same hour, nothing left for you. The other two ideas considered were a kinetic-type film over a dashboard (the category's film) and a single held shot of the clock (kept as the bookends).

## Beats and what each buys

| # | Time (s) | Buys: the viewer … |
|---|---|---|
| 1 | 0.0–3.6 | recognises their own night: it's late and the phone is still asking for work |
| 2 | 3.6–7.2 | feels the six apps and their bill as real charges on their own phone (the camera pushes into "$120/month") |
| 3 | 7.2–10.6 | sees it never stops (the stack overflows, the phone shivers) |
| 4 | 10.6–14.2 | sees the other way it goes wrong: the business in a notes app, ending on Sarah |
| 5 | 14.2–17.8 | watches one app take the place of the pile (Ivy's icon draws them in) |
| 6 | 17.8–21.2 | gets a place to ask, and a breath before the payoff |
| 7 | 21.2–24.9 | sees a plain question answered from the business (Sarah, $360, 9 days overdue) |
| 8 | 24.9–31.7 | sees Ivy do the task, not describe it (the invoice draft; the long ask) |
| 9 | 31.7–34.4 | watches the workflow build itself and go out only after one tap (the hero frame: f999, the touch on Approve) |
| 10 | 34.4–44.9 | feels the relief (the same 11:48, empty), then knows the name, the line and how to start |

## What is real, and what is illustrative

- **Real (from the client or the capture of joinivy.ai on 2026-11-30):** the voice-over (the client's recording; takes chosen, not altered); the logo and app icon files; Ivy's chat styling (colours, radii, sizes, the green send button read from the live site's CSS); "Ask Ivy anything..."; "Draft ready for your approval:"; the check-chip style; "Draft created: 3 × $120 = $360, due in 14 days" (the site's own example); Ivy's greeting (built from the site's "She knows your clients, your numbers, and your calendar" and "take the admin … off your plate"); $8.99/week or $374.99/year, 14 days free, $0 today, joinivy.ai.
- **As asked by the client, differing from other sources:** "$120/month" for the six apps. The voice-over says "over $150 a month"; the site's table says $106+/month for five tools. One constant (`PRICE` in `film.js`).
- **Illustrative (rebuilt, plausible, not presented as a real account):** the lock-screen notifications and their senders (Jordan, Maya, Marcus, Dana, the Parkers, the Lees; Sarah is the site's own example client), the bank notification, the notes page, Invoice #1042, the workflow card's contents, Ivy's closing notification, the home screen and its generic app tiles. iOS furniture is the skill's `native-ui` at true proportions; Notes is a rebuild.
- **Made in code (no AI imagery):** the duvet (numpy height field, weave and two light maps, `tools/ground.py`); the score and every sound effect (numpy synthesis, no samples).
- **Third parties:** HoneyBook, Calendly, Acuity, Mailchimp, Squarespace and DocuSign appear by name only, on generic tiles; no third-party marks.

## Gates (numbers from the scripts)

Final render `film/final.mp4` checked with `look.py --expect 44.93 --expect-audio` and the page with `lint.mjs`:

_Pending: filled in from the final render (look.py G0, G2, G3 and the audio checks; lint.mjs G5 already passes on the page)._

- **G1 proof readable (by eye):** the readable objects are magnified by the camera: chat text 15–16 pt at 2.95–3.74× (44–60 px, 0.041–0.055 H), the bank notification body at 3.55× (53 px), the note's lines at 2.6× (44 px). The phone screen is ~0.6 W in the chat and cropped by the frame top and bottom.
- **G4 one hero per frame (by eye):** one object per frame on the sheet: the clock, the stack, the bank line, the note, the icon, the newest bubble or card, the mark and one line.
- **Text audit:** every visible text node sampled every 0.2 s across the cut (144 distinct strings) and checked against the brief's never-list: no em or en dashes, no "OS", no AI vendor, no fee claim, no team or seat wording, no integration claim, no reviews or ratings. Zero hits.

## The sheet, one sentence a frame

_Pending: one sentence per frame of the final render's contact sheet._

## Sound

- First big sound: the groove's first downbeat on "Ivy does the work", after a breath where the bed has cleared.
- Music dips under every spoken phrase (9 dB, 80 ms in, 300 ms out) and is cleared entirely for ~0.4 s before "Ivy replaces all of it".
- Hand-placed hits: Ivy's icon landing, the tap on Approve (Ivy's two notes, D then A, the film's loudest effect), and the dive into the icon. A haptic buzz per notification is the night's texture, not a hit.
- The score covers the whole cut (no silent tail) and resolves on the URL.

## What I would still improve

- **Energy:** the mean frame-to-frame change sits below the human band (a dark, calm, legible film by choice, and the client asked for readable pacing). A version with more cuts inside the night act would raise it.
- **The world:** the duvet is code-built; a real photographic plate of a bed at night (shot, not generated) would make the opening more physical.
- **The figure:** "$120/month" on screen against "$150" in the voice-over; one of them should change.
- **Third-party names:** the new site uses generic categories ("Client management app", "Scheduling app"); the notifications could do the same if the client prefers not to name competitors.
