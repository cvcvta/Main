# Ivy · "11:48 PM" — storyboard

Voice-led, 45.0 s, 1920×1080, 30 fps. Built with the motionmaxxing method (idea → world → beats → build → gates).
Cue times are measured from the client's own voice-over (`film/vo.json`); frames are at 30 fps.

## PAGE

| | |
|---|---|
| **Problem** | A one-person service business runs on six apps (and pays for them every month), or worse, on memory and a notes app. The admin happens at night. |
| **Audience** | Solo photographers, trainers, coaches, estheticians, consultants. Watching on the site ("Watch the video") or in a feed, likely with sound. |
| **Goal** | Start the 14-day free trial at joinivy.ai. |
| **Emotion** | From 11:48 PM dread (the phone won't stop asking for things) to relief: the same 11:48 PM, nothing to do. |

**The one true thing:** you say what you need in plain English, Ivy does the work, and nothing goes out without your one tap. (Site: "AI that does the work, not a chatbot." / "Asks before it sends.")

## Brand inventory (from the capture of joinivy.ai, 2026-11-30)

| Look at | Found |
|---|---|
| Logo shape | IVY, a heavy slanted grotesk, white on a dark-green rounded square (the app icon). |
| Core control | The chat composer "Ask Ivy anything..." with the green send arrow; "Draft ready for your approval" with green check chips. |
| Signature material | Chat bubbles in two greens, approval chips, plain-English answers with real numbers ("3 × $120 = $360, due in 14 days"). |
| Key verb | Does (the work). Approve. |
| Success moment | "✓ Invoice sent." after one tap. |
| Voice | Plain, warm, specific, a little dry: "It's 11pm and you're still doing admin." "No per-seat math." "She knows your clients, your numbers, and your calendar." |
| Colour logic | Near-black `#0E100F` and deep green `#0B2620` surfaces, ink `#ECF0F1`, one accent `#4CBA7F` for action and done. |
| Type | Neue Haas Grotesk Display/Text → Helvetica Neue → Inter (the site only ships Inter). |
| Would never | Hype, sparkles, AI orbs, glitch, a team or seat count. |

## Ideas (three kinds) and the pick

1. *First idea (set aside):* kinetic type of the VO over a dashboard, logo at the end. The category's film; any AI assistant could run it.
2. *UI documentary of one night:* the viewer's phone at 11:48 PM. The lock screen fills with six apps' demands and the bill; a messy note holds the business; Ivy replaces the pile; one real case (Sarah's unpaid sessions) is asked, drafted, built and approved in one tap; the same lock screen at 11:48 is empty.
3. *Stillness that breaks:* a single held shot of the clock; the notifications pile in; one tap clears everything.

**Pick: 2**, keeping 3's held clock as its bookends. It is built from Ivy's own material (the site's chat widget, its approval chips, its real sentences), follows one specific case with stakes, and its ending is the brand's own claim made visible: the same hour, nothing left for you. Cover the logo and the chat widget, approval chips and "Draft created: 3 × $120 = $360" still say Ivy.

## Film system

| | |
|---|---|
| Shape | UI documentary of one night, voice-led; bookended by the same 11:48 lock screen |
| Length | 45.0 s (1350 f); last spoken word 41.0 s; captions after |
| Clock / grammar | Smooth 30 fps; shutter blur (render.mjs `--shutter 180 --subframes 8`), no per-element smear |
| Type | Inter for the phone and the product UI (iOS SF stand-in; the site's own fallback); Aileron 400/600 for the brand's lines (Neue Haas Grotesk / Helvetica Neue stand-in, as in the brief) |
| Accent | Ivy green `#4CBA7F`: Ivy acting or done. Second signal: iOS red badges = "needs you" (act 1 only) |
| Carrier | The 11:48 lock screen (open and close, same framing); Sarah's unpaid sessions (the note, then Ivy's answer, the invoice, "Invoice sent."); the Ivy icon (lands, is tapped, sends the last notification, is dived into) |
| Touch | One family: a translucent contact point that comes down onto the glass; the target squashes a frame later |
| Overshoot | Spent once: the Ivy icon landing on the home screen |
| Hero frame | f999 (33.30 s): the approval card magnified, the touch on "Approve", the duvet around the phone lit green by the screen |

## World per act

| Act | Ground | Light | Depth | Texture | Sound |
|---|---|---|---|---|---|
| 1. 11:48 PM (0–17.8 s) | A cotton duvet (code-built plate, `tools/ground.py`) with folds and a pillow edge; the phone lies on it | The screen is the key: cold white-blue, stronger with each notification; bright warm white when Notes opens; faint blue window light from top left | Phone on the fabric, folds falling into dark | Weave, grain | Room tone, a haptic buzz per notification, a low uneasy pad; silence before "Ivy replaces all of it" |
| 2. Ivy (17.8–34.4 s) | The same duvet, now lit green by Ivy's UI; the camera mostly macro on the screen | Ivy green from the screen; a green bloom on the approval | UI magnified by the camera, the phone edge and lit fabric at the sides | Grain | The pad warms into a D major bed; soft keys under typing, a send pop, one hit on Approve (Ivy's two-note motif) |
| 3. 11:48 PM again (34.4–45 s) | The duvet in cool dim light; then the app icon's own green field | Dim cool screen; then the icon's green, softly lit | The lock screen, then a flat field with one mark | Grain | Near silence on "nothing to do", a soft rise into the dive, the name lands on the motif, quiet tail |

## Importance budget

10 beats; importance 3 on two (beat 5, the turn; beat 9, the approval) = 20 %.

## Beats

| # | Role | Imp. | Buys: the viewer … | Picture with the text covered | VO | Frames |
|---|---|---|---|---|---|---|
| 1 | hook | 2 | recognises their own night: it's late and the phone is still asking for work | macro on a lock-screen clock, pulling back to a phone glowing on a duvet; the first notification rolls up | "It's 11:48 PM and you're still doing admin," | 0–108 |
| 2 | proof (problem) | 2 | feels the six apps and their bill as real charges on their own phone | notifications stack one per app, the phone buzzing; the camera pushes into one bank notification until its amount fills the frame | "over six apps, over $150 a month," | 108–217 |
| 3 | proof (problem) | 1 | sees it never stops | snap pull-back; the stack overflows, the phone shivers on the duvet | "and you're left overpaying and still doing it all yourself." | 217–319 |
| 4 | turn (contrast) | 2 | sees the other way it goes wrong: the business is a messy note | hard cut on "Or worse": a white notes page floods the bedding with light, a brain dump scrolls and lands on Sarah's unpaid sessions | "Or worse, your whole business lives in your memory and your notes app." | 319–426 |
| 5 | turn | 3 | watches one app take the place of the whole pile | the note closes into its icon; seven badged icons; Ivy's icon drops in and draws them in | "Ivy replaces all of it." | 426–534 |
| 6 | breath | 1 | gets a place to ask, and a moment before the payoff | a touch on the icon; the app opens out of it; the camera rides down to the composer past Ivy's greeting | "And here's the best part, and nobody else has it." | 534–637 |
| 7 | proof | 2 | sees a plain question get a real answer from the business | "Who hasn't paid me?" typed as it is said; Ivy answers with Sarah, $360, 9 days overdue | "Ivy does the work. Who hasn't paid me?" | 637–748 |
| 8 | proof | 2 | sees Ivy do the task, not describe it | "Draft the invoice." → "Draft created: 3 × $120 = $360, due in 14 days." with the invoice | "Draft the invoice." / "When a new client books, send my welcome packet and schedule an intro call." | 748–951 |
| 9 | proof (hero) | 3 | watches the workflow build itself and goes out only after one tap | the workflow card builds row by row; "Draft ready for your approval"; one touch on Approve; chips flip to "Invoice sent." "Workflow on."; the room lights green | "She builds it, you tap approve." | 951–1031 |
| 10 | close | 2 | feels the relief, then knows the name, the line and how to start | the screen sleeps; the same 11:48 lock screen, empty but for one note from Ivy; the camera dives into her icon; the icon's own green and wordmark; the line lands on the voice; three captions replace each other | "11:48 PM, nothing to do." / "Ivy, the AI that runs your back office." | 1031–1350 |

Seams: 1→2→3 one continuous shot (camera only). 3→4 hard cut on motion at the contrast word. 4→5 the app closes into its own icon (the interface's gesture). 5→6 the icon is tapped and opens (the same gesture reversed). 6→9 one shot inside the app. 9→10 the screen sleeps (2 dark frames) and wakes in the opening's exact framing. 10 dive: constant octave into the icon, which becomes the end ground.

## Checks (before building)

- **G1:** chat text 15–16 pt × camera 2.9–3.1 = 44–50 px (≥ 0.04 H); the phone screen is 0.6 W and cropped top and bottom. The bank notification at 3.55× = 53 px body text.
- **G3:** the CTA runs from the dive (37.4 s) to the end (45.0 s) = 17 %; the URL lands at ~43.7 s and the end hold is under 1.4 s.
- **G4:** one hero per frame: the clock, the bank amount, the note's line, the icon, the newest bubble, the card, the mark.
- **Chrome audit:** no labels, counters, corner names or progress bars. All text is the product's own UI, the phone's own furniture, or the brand's line and offer.
- **Captions:** the client asked in the recording for the price, trial and URL to be captions rather than spoken; they replace each other one at a time (no footer stack).
