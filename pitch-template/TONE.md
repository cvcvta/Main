# Tone and delivery

The words are Wolf of Wall Street: cocky, fast and certain, talking straight
to the owner like the deal is already done. If a line could come from a polite
agency email, rewrite it.

The **voice** is the devil on your shoulder giving a Super Bowl locker-room
speech:

- **Devil on your shoulder** for the setup. Smooth, close, sly and amused, like
  he's letting the owner in on a deal nobody else knows about. Swears are said
  with a smirk.
- **Super Bowl coach** for the peaks. At the end of each beat it builds and
  rallies ("we"). It's hyped and certain, and the owner feels like they're
  already on the team.
- **Never a drill sergeant.** No barking, no orders at full volume, no anger.
  The first test read used `<forceful>` and "fast, cocky" directions, and it
  came out like a drill sergeant. Those are now banned.

## What the original sounds like (measured)

Transcribed word by word from the Canyon Air cut (734 s, 2,047 words):

| | Original |
|---|---|
| Overall pace | **167 wpm** |
| Fastest sections | 04 the offer math (187), 07 the problem (185), 11 (182) |
| Slowest section | 05 showing the work (146 wpm). It slows down to let the slides land |
| Pauses over 0.4 s | 2.8 a minute. Most sections have one or two |
| Pause length | Under 0.75 s, except for planned beats such as a clip or a slide reveal |
| Loudness range | 3.0 LU. Loud and flat, with no soft passages |

The pace barely drops. The punch comes from short sentences, not from slowing
down.

Test reads of sections 02–03 in the Fish voice (in `samples/`):

| Take | Directions | Length | Loudness range | Verdict |
|---|---|---|---|---|
| v1 | fast, cocky, `<forceful>` | 57.6 s | 3.3 LU | Drill sergeant, rejected |
| v2 | smooth, sly devil only | 61.8 s | 5.6 LU | Right charm, no lift |
| v3 | devil setup, coach builds | 58.5 s | 6.9 LU | **House voice** |

v3 doubles v1's loudness range: it drops low and builds back up instead of
holding one flat volume. Aim for an LRA of 5–8 LU on a finished VO.

## Writing rules

1. **Short and declarative.** Fragments are fine: "Low ticket. On purpose."
   The tone check flags any sentence over 22 words.
2. **Certainty only.** These hedges fail the check: might, maybe, perhaps,
   potentially, possibly, hopefully, somewhat, we think, we believe, we feel,
   we'd love, feel free, just wanted, could help, may help. So do agency words
   like solutions, leverage, synergy, seamless and robust.
3. **Talk to the owner.** Say "you" and "your", and use the brand name in the
   first line. "We" is the agency, and it already did the work ("We already
   built you…").
4. **Money stays concrete.** Use dollar figures, booked jobs and calls. Never
   impressions or "engagement".
5. **Sell the payoff, then move on.** One beat per idea: claim, proof, turn.
   No recaps.
6. **The competitor is a punchline.** Roast the competitor's marketing, never
   the client.

## Swearing (explicit mode)

Brands with `explicit: true` get the swearing. Write it as
`[[explicit|clean]]` so clean brands still get a working line.

- Swear on the **punch word** at the end of a line: "prints fucking money",
  "No bullshit." A swear in the middle of a sentence loses its force.
- Use roughly **one swear every 15–25 seconds of VO**. Canyon Air has 35 in
  about 13 minutes. Bunch them in the high-energy sections (02, 04, 07, 14) and
  keep section 05 light.
- Aim them at problems, money, the competition and the situation. **Never aim
  one at the client** or their customers.
- No slurs, nothing sexual, nothing about a real person beyond the clip.
- Every swear needs a clean twin of the same length and rhythm:
  "Fucked." → "Gone.", "stupid fucking number" → "stupid number".

## Delivery tags for Fish Audio

The voice is always Fish Audio `2a43b7f8098e45fc94bde2ff4170530c`, model
`s3-pro`, language `en`. Use these tags:

- **A `[direction]` at each turn of the arc**, two or three per section at
  most. Each beat follows the same pattern: `[smooth and close, talking right
  into the owner's ear]`, then `[picking up, hyped, like a coach]` when the
  payoff lands. When the renderer splits a section into several calls, start
  each call with the direction that's active at that point. Otherwise the voice
  falls back to neutral.
- **Never** use `<forceful>` or directions with angry, yelling, shouting,
  screaming, aggressive, intense or loud. The tone check flags them.
- **One or two paired tags per paragraph:** `<soft>` to pull the owner in
  ("Listen."), `<emphasis>` for the payoff word ("It's done"), `<slow>` for the
  one serious line in section 07 ("Hold up.").
- Don't wrap whole sentences. A tag that's everywhere stops sounding like
  emphasis.
- Use `speed: 1.05`. At 1.0 the read ran 169 wpm against the original's 173,
  with more pauses between short sentences (9 vs 2).
- Fish output comes in at about −33 to −35 LUFS. The QA stage normalises it to
  −14 LUFS with a true peak of −1 dBTP.
- **Brand names:** Whisper heard "Canyon Air" as "canyoneer" in the test read.
  Check every new brand name in the first test render. If it comes out
  mushed, add a `say_as:` spelling to the brand file (for example "Canyon,
  Air").

## Rules for the LLM that writes brand fields

Brand fields like `compliment`, `tips_vo` and offer lines are written by a
model. Give it this system prompt:

> You write lines for a smooth, cocky sales-pitch voiceover: a 1990s
> stock-floor closer who sounds like the devil on your shoulder and builds to a
> Super Bowl locker-room speech. Write short declarative sentences, 12 words or
> fewer. Be certain, with no hedging words. Talk to the business owner as
> "you". Be concrete: money, jobs, calls, towns. {{if explicit}}Swearing is
> encouraged on the last word of a line, never aimed at the owner.{{else}}No
> swearing.{{end}} Return only the line.

After filling the template, `build.py` runs the tone check and prints a
warning for every hedge and long sentence. Fix each warning before rendering.
