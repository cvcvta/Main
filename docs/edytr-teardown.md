# Edytr.ai teardown: how it actually works

Researched 10 December 2026 from edytr.ai's public pages: the landing page, `/briefs`,
the inlined app bundle (build `20261126023731`) and the public OAuth/MCP metadata.
The server-side prompts (the "skills") sit behind login and were **not** visible.
Everything below comes from client code and public copy, so it describes the
pipeline's shape, gates, rules and data. It does not include their exact prompt text.

---

## 1. The one-paragraph version

Edytr takes **one structured brief**, has **Claude write a clip-by-clip script**, and
generates **real-photo cast sheets** (Seedream 5.5). It then stops for **human
approval** of the script, the voice or song, the cast and a **first rendered clip**.
Only after that does it render every clip on the **user's own video-engine key**
(Seedance 2.5 by default). Each clip goes through **Gemini picture QC**, then the
clips are stitched with **ElevenLabs voices**, and the finished cut is **checked
word for word against the script with speech-to-text**. Revisions are **per
segment**: a note at a timestamp re-renders only that clip. Their main delivery
channel is now an **MCP connector**: the user's own Claude does the writing with
Edytr's skills, and Edytr's server renders, stitches and stores the ad.

---

## 2. Architecture

| Layer | What they use | Evidence |
|---|---|---|
| Frontend | One 650 KB HTML file, vanilla JS, hosted on Vercel | `home.html` |
| Auth + DB | Supabase (`rypadtkemtqsgwsejbnt.supabase.co`) | tables below |
| Media storage | Cloudflare R2 (`edytr-media…r2.cloudflarestorage.com`) | preconnect, connector setup |
| API | A single `POST /api/engine` with an `action` field | 21 actions, section 6 |
| Writer | **Claude** ("Writes every script, plans fixes and runs checks") | own-keys panel |
| Picture QC | **Gemini** ("Picture check on every clip") | own-keys panel |
| Voices + timing | **ElevenLabs** (voice design from a "Voice:" line, word and lyric timing) | own-keys panel, `/briefs` |
| Speech-to-text | **OpenAI** ("timing, song intros, your own songs") | own-keys panel |
| UGC creator photos | **VidLab** | own-keys panel |
| Cast photos | **Seedream 5.5** ("real, unretouched photographs") | `/briefs` |
| Video models | Seedance 2.5 (default), Wan 4.0, Kling 3.0 Omni, Gemini Omni Flash | model picker |
| Render engines (BYO key) | Higgsfield (best), Sume (one key, many models), Kie (slow, cheap), Revana (cheapest) | `ENG` object |
| Distribution | MCP server at `edytr.ai/mcp` (OAuth 2.1, PKCE, dynamic client registration, scope `ads`), plus a Grok connector at `edytr.ai/grok/<token>` | `.well-known` endpoints |

Supabase tables: `brands`, `jobs`, `job_versions`, `job_notes`, `my_keys`, `orgs`,
`profiles`, `referral_claims`.
RPCs: `approve_job`, `cancel_job`, `delete_job`, `request_fix`, `my_connector_links`,
`founding_spots_left`, plus admin RPCs.

### Two ways to make an ad
1. **Connector (recommended in their onboarding).** Claude (or Grok) runs Edytr's
   skills on the user's own Claude plan and calls Edytr's MCP tools. Each seat gets
   its own URL, `https://edytr.ai/mcp/<token>`. The user also allows
   their R2 host under Claude's network egress so that **Claude can stitch the ad
   itself** in its sandbox. On the free trial the web app's Generate button now says
   "Ads are made from your own Claude now" (`web_generate_paused`).
2. **Web.** It uses the same `/api/engine` pipeline and needs the user's own Anthropic key
   unless the account has an "own writer".

This is the biggest structural point: **the writing intelligence is shipped as
Claude skills over MCP.** The heavy LLM work runs on the customer's Claude plan,
and Edytr's own cost is only orchestration and stitching.

---

## 3. The pipeline, step by step (job state machine)

```
start ──► pending ──► "Writing the script" (5%)
                         │
                         ▼
                   cast_review  ◄── human gate (needs: avatar_pick for UGC)
                   │  • script, clip by clip (rewrite with a note)
                   │  • song / voice-over take (remake with a note)
                   │  • cast sheets per character (fix with note + up to 3 ref pics, max 6 regenerations)
                   │  • FIRST CLIP preview (approve, or remake only that clip)
                   ▼  cast_ok
                rendering  (per clip, "Clip n/N")
                   │  • Gemini picture check per clip, auto re-roll ("phase: reroll")
                   │  • content-check block → user can find/replace words in that clip, or skip it
                   │  • out of engine credit → paused:'credit', resumes by itself after a top-up, keeps clips
                   ▼
                stitching  (voice, timing, STT word check, restore words lost at cuts)
                   ▼
                  done ──► review editor ──► revising ──► done (v2, v3…) ──► approved
failed (≥23%) → "Resume" keeps finished clips; failed (<23%) → "Try again"
```

The client polls `action:'tick'` every 6 s. **The tick drives the server-side state
machine** (a serverless "advance one step" pattern, so no long-lived worker is needed).
Jobs keep rendering after the tab closes, and the UI resumes polling on reload.

### Review editor (after done)
- **Notes at a timestamp**, with up to 4 pictures. **Fix changes** re-renders only the
  segments with open notes. Versions are stored in `job_versions`.
- **Extend the ending**: one new 5–15 s clip that opens on the last frame, with the same
  people and place. Priced first with `dry:true`. Not allowed for song and VO formats,
  which are timed to their audio.
- **New hook (keeps the body)**: only the opening is re-made.
- **Cut range**: removes a section.
- **Captions**: Clean, Bold, Box or Cinema; size, position and spacing. Written from the
  script and timed to the voice. **No re-render.**
- **On-screen text overlay** (UGC): hook title words, style, height, timing, stickers.
  No re-render.
- Approve locks the version as final.

---

## 4. Their quality mechanics

These are the parts that are easy to miss when you copy the visible flow.

1. **The brief is a schema.** Every format has a fixed template: FORMAT, HOOKS, CAST,
   LOCATIONS, PRODUCT, SCRIPT and END CARD (see section 7).
2. **Character lock line**: age, build, hair, wardrobe colours, one accessory, and a
   `Voice:` line (age, sex, accent, feel). **Each voice is generated from that line**,
   so no two characters sound alike.
3. **Every clip is generated on its own from text.** "Anything left out gets
   guessed, and guessed differently in the next clip." The script writer therefore has to
   restate the full visual description in every clip prompt, and the reference sheets
   carry identity.
4. **Each outfit gets its own reference image** at cast review, so clothes never drift
   between clips.
5. **Cast and location boards are real photos** of ordinary-looking people, not models,
   generated before any video. A user-supplied "Marcus sheet" is used as-is, with no
   redraw; a "Gloria photo" is used as the face.
6. **Spend gates.** Nothing renders until the script, voice, cast and first clip are
   approved. A quote is shown before start, with a confirm when it is over $25.
7. **Per-clip QC with automatic re-rolls** (Gemini vision) before the user sees anything.
8. **Word-level audio verification**: STT on the stitched cut, compared word by word with
   the script. Words lost at a cut are put back.
9. **Pacing maths is baked in.** Speech runs at 2.2 words/s (2.3 for narration, 2.5 for UGC,
   about 2 sung words/s). No speech runs over about 35 words. For narrated formats
   (whiteboard, clay), **each new shot starts on the first sound of a narrated word,
   roughly every 2.2 s, with a new shot on every list number.**
10. **No readable text inside clips.** Offer, price and CTA go on an end card. Captions are added
    in post.
11. **No music by default.** Clips carry dialogue and sound only. Singing ads carry their own song,
    or the user's uploaded song (max 20 MB), and the whole ad is cut to it.
12. **Pronunciation.** Brand and ingredient names are respelled for TTS automatically, with a
    `SAY IT LIKE: Restora = reh-STOR-ah` override.
13. **Numbers are written as words** in anything spoken.
14. **Hook multiplexing.** `WHAT TO MAKE: Hook N + body, word for word. Ignore other
    hooks.` The UI's "All 5 hooks" option starts 5 jobs, one per hook, with the same body.
15. **Script fidelity.** The user's lines are kept word for word. Edytr only adds camera, look
    and cut.
16. **Long-form** runs up to 25 minutes. Long scripts are written in parts.

---

## 5. Formats (the "templates")

Each format is a **beat skeleton plus a style lock**. These are the client-side
definitions; the server-side style prompts are not visible.

| id | Name | Beats |
|---|---|---|
| `drama` | Drama (Netflix-type scenes) | Cold open → Conflict → Turn → Reveal → Payoff |
| `mtrx` | Episode | Previously → Hook → Case file → Mechanism → Cliffhanger |
| `sing` | Singing ad | Verse 1 → Pre-chorus → Chorus (product) → Verse 2 (proof) → Final chorus (offer) |
| `pixar` | Pixar story | Ordinary world → Inciting moment → Struggle → Discovery → Happy ending |
| `babydrama` | Baby drama | Cold open → Official route → The peer → The weeks → Mirror and offer |
| `ugc` | AI UGC | Hook → Story → Mechanism → Proof → Offer (pick 1 of 4 creators first) |
| `gamecut` | Game cutscene | Cold open → The problem → The product → The punchline |
| `storybook` | Storybook history | The question → The proof → The shortcut → Your counter → The one company |
| `claymation` | Claymation | Hook → The symptom → Inside the body → Why fixes fail → Product and offer |
| `fairytale` | Fairytale | Hook → The turn → The change → Close |
| `macro3d` | 3D explainer | Hook → How it works → The product → Close |
| `comic` | Comic story | Cold open → The story → The twist → Product |
| `street` | Street interview | The question → The test → The reveal → Hand-over |
| `sitcom` | 90s sitcom | Cold open → The bit → Failed fixes → The fix → Callback |
| `whiteboard` | Whiteboard | Hook → Wrong fixes → Real cause → Product → Offer |
| `rubberhose` | 1930s cartoon | Hook → Back then → What changed → Product → Close |
| (swipe) | 1:1 swiper | Format detected from the reference video |

Recurring story patterns worth stealing:
- **Mirror ending**: the opening scene again, now fixed (singing, baby drama).
- **Dated change**: "week one…, week four…" (singing, clay).
- **Peer handover**: a friend or mate brings the product; the product is not the hero, the relationship is.
- **Named specifics**: "Mia's school play, second row".
- **One object** that runs through the whole story (singing).
- Episodes: three locations (public failure, private verdict, small breakdown), a dated stake,
  no product in episode 1, and an unanswered question at the end.

---

## 6. `/api/engine` actions (full list)

| Action | Purpose |
|---|---|
| `quote` | Price estimate for `{seconds, resolution, format, engine}` → `{estimate_usd, balance_usd, enough}` |
| `doc` | Chunked upload of brief files (3 MB parts, base64) |
| `start` | Create a job (payload below) |
| `tick` | Advance and poll the job → `{status, stage, progress, clips, paused, needs, error}` |
| `cast` | Get cast sheets, script review, song, first-clip preview |
| `cast_fix` | Regenerate one character `{n, note, images[]}` (max 6) |
| `cast_use` | Use the user's own image for a character |
| `cast_ok` | Approve cast or first clip → render the rest |
| `script_fix` / `song_fix` | Rewrite the script or remake the song/VO before render |
| `preview_fix` | Remake the first clip with a note |
| `avatar_pick` / `avatar_more` / `avatar_use` | UGC creator: pick 1 of 4, get 4 more (limited rounds), or upload your own |
| `resume` | Resume a failed job; `{scene, find, replace}` or `{scene, skip:true}` for content-blocked clips |
| `extend` | Add an ending clip from the last frame (`dry` to price) |
| `hook` | Re-make only the opening (`dry` to price) |
| `cut_range` | Remove `{from, to}` |
| `captions` | Burn or remove captions with style options |
| `overlay_get` / `overlay` | Edit on-screen text and stickers |
| `download`, `thumbs` | Signed URLs |
| `st_*` | Statics pipeline (below) |

`start` payload:
```json
{
  "action": "start", "engine": "higgsfield", "brand_id": "…", "format": "drama",
  "aspect": "9:16", "brief": "WHAT TO MAKE: HOOK 2 … \n\n<brief text>",
  "files": [{"key": "…", "kind": "reference_video", "name": "reference"}],
  "images": ["data:image/jpeg… (product photos, ≤4, 1280px)"],
  "image_names": ["side view.jpg", "label close-up.jpg"],
  "elements": [], "language": "en", "length": "60s", "resolution": "480p",
  "creator_image": "…", "creator_name": "…", "vmodel": "seedance-2.5",
  "approve_cast": true
}
```
A product photo is **required**; the job will not start without one. **Image file names are
passed as semantics**: name each photo by what it shows.

---

## 7. Brand context and brief schemas

### Brand (`brands.context_md`)
Sources: a landing URL ("fastest": pulls offer, claims, reviews and look), a context file
("most accurate": md, txt, pdf or docx up to 3 MB) and Triple Whale (top ads and spend, optional).
The template they hand out:
```markdown
# Brand context
## Product        Name, what it is, price, offer.
## Who it is for  Age, situation, the moment they feel the problem.
## Pains          -
## Mechanism      Why it works, in one plain sentence.
## Proof          Reviews, numbers, experts, before and after.
## Angles that work -
## Voice          How the brand talks. Words to use.
## Never say      -
```

### Brief (drama example; every format follows this shape)
```
FORMAT: /drama · 9:16 · 60 seconds
PRODUCE: Hook A                       (or WHAT TO MAKE: Hook 1, then the body…)
MODEL: Wan 4.0                        (optional; default Seedance 2.5)
HOOKS
A: <what we see>. NAME: "<first line>"   (start on the conflict, never set-up)
B: …  C: …
CAST
NAME, age: build, hair, wardrobe with colours, accessory. Voice: age, sex, accent, feel.
  (several outfits → list each outfit and the scenes it is worn in)
LOCATIONS
[PLACE]: what it is, time of day, the one light source, 2–3 props.
PRODUCT
Exact name. Photos: "side view", "label close-up". Appears: scene. Used by: NAME. Before it: <what they used>.
SCRIPT
[PLACE]
NAME: line          (≤35 words, numbers as words, (tone) when it matters)
(action we can see)
NAME (V.O.): line   (heard over the scene, not said to camera)
SAY IT LIKE: Brand = BRAND-respelled
END CARD
product · offer · call to action
```
Format-specific fields: SINGER / THE OBJECT / STORY (singing), NARRATOR / NARRATION with
`(show: …)` or `(draw: …)` per sentence / INSIDE THE BODY (clay, whiteboard), SHOW / EPISODE /
STAKE (episode), CREATOR / HOOK TEXT / SHOWS (UGC), PREMISE / STEPS / THE TURN (storybook), and
baby age in months plus adult role plus adult voice (baby drama).

Length check: spoken words ÷ 2.2 = seconds.

### Swipe (reference video)
Upload up to 1 GB / 10 min. "Studies it shot by shot (picture, speech, captions, sound)".
The format is auto-detected. Two modes:
**1:1** (your script laid onto the reference's shots, order and timing) or **same format, new
story** (the reference supplies only the look and pacing). The cast is always new; the reference's characters,
brands or wording are never reused. One reference per brief.

### Statics (admin-only beta)
`st_start {mode: 'new' | 'replicate', funnel: 'MOF' | 'BOF' | 'both', count, aspect: '4:5',
product_keys, notes}`, "formats decoded from hundreds of long-running winners, refreshed
every day". Each output has a format, headline, angle and funnel tag. `st_redo` redoes one
with a note, and `st_ctx_auto` builds brand context from a URL.

---

## 8. Business model (for context)
- Pricing: trial (5 ads, up to 3 minutes each), Solo $1,499/mo (1 brand, 10 ads a day, 1 concurrent render),
  Team $3,500/mo (Black Friday price; normally $5,000; 2–5 seats, 25 ads a day per seat, 3 products, 5 concurrent renders),
  and Enterprise (custom, up to 20 concurrent renders).
- **Rendering on the customer's own engine key, at cost.** Their live price table
  ($ per second): Higgsfield .14 / .31 / .79, Sume .103 / .231 / .569, Revana .115 / .30 / .70 (+$0.12 a job)
  at 480p / 720p / 1080p.
- Referrals pay 20% recurring. A post on X earns 5 more free ads.
- Marketing claim: 30–45 min per ad, versus about 4 h by hand.
- The Copywriter ("Stage 5" aggression), Copy chief and Ad breakdown ("Harry Delmege
  framework": awareness stage, Life Force 8, NESB, positioning, hook, body checklist) tools
  are **disabled** ("That tool is no longer available") and were only UI samples.

---

## 9. Why a clone usually doesn't match their output, and what to build in Persona OS

If Persona OS sends a brief straight to a video model, it will miss most of what
makes Edytr's output hold together. In priority order:

1. **Structured brief intake → normalised job spec.** Parse the brief into
   `{format, hooks[], cast[], locations[], product{photos[], appears}, script[], end_card}`
   before writing anything. Reject or ask when a cast member has no `Voice:` line or a
   location has no light source.
2. **The script writer outputs a clip list, not prose.** Each clip (4–15 s) has a label, seconds,
   lines, the full restated visual description, the characters present, the location, the
   reference images to attach, and a camera note. Fit the duration to words ÷ 2.2.
3. **Reference assets first.** For each character: a face plate plus one image per outfit
   (photoreal, ordinary people). For each location: a plate. Then the product photos, named
   by view. Pass these as `image_urls` to Seedance 2.5 reference-to-video (this repo's
   `seedance25` client already does that).
4. **Human gates**: script → voice/song → cast → first clip. Make each one fixable with a
   note, and only re-make what was flagged.
5. **Voices from the cast line** (ElevenLabs voice design), with TTS per line and forced
   alignment for timing. Let the video model lip-sync to the supplied audio (Seedance
   `audio_urls`), or generate audio natively and verify it.
6. **Per-clip QC loop**: a vision model checks identity drift, extra people, readable
   text, product shape and glitches, with automatic re-roll up to N times.
7. **Stitch, then verify**: STT on the final cut, word-diff against the script, and repair
   dropped words at cuts. Captions come from the script timing, not from a fresh transcript.
8. **Segment-level revisions** keyed to clip boundaries; version every cut.
9. **Format packs** as data: beats, pacing (words/s, shot-change rule), style lock
   prompt, audio mode (dialogue / narration / song) and allowed lengths.
10. **Deliver it as an MCP server plus Claude skills.** This is Edytr's current
    strategy: the writing happens on the customer's Claude, and you host only the
    render, stitch and storage tools.

The installed Claude skills already cover much of this: `drama-ad-machine`,
`ad-assets`, `castkit-v1`, `scenecraft-v1`, `seedance-2-5-prompts`,
`clone-seedance-video` (swipe), `song-style-ad`, `vox-animated-ad` and `ugc`.
What is missing is the **orchestrator**: the job state machine, the gates, the QC loop,
the STT verification and the segment-level revisions that tie them together.
