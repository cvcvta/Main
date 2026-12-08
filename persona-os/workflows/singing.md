# Singing ad: "Your pitch as a story song"

**What it is:** an animated story told entirely as one original song, sung in first person by the customer character.
**Pipeline:** `song` · **Length:** 30/60 s · **Shots:** 8 to 14 · **Cast:** 1 to 3 (1 lead singer)

### How the song pipeline differs
1. The **song is generated first** and is the only audio in the final ad.
2. The song is transcribed to get the exact timing of each lyric line and the beat grid.
3. Only 1 to 2 shots are lip-synced singing; the rest are B-roll cut on the beat.

---

## Step 2 Script (lyrics + song style)
System: `prompts/02-script.md` plus:
```
Singing ad rules:
- Output: a title, a music style prompt, and lyrics with sections [Verse] [Pre-Chorus] [Chorus] (30 s: verse + chorus;
  60 s: verse, pre, chorus, short verse 2, chorus).
- First person, sung by the customer: verse = the problem in specific detail, pre-chorus = discovery, chorus = the payoff
  with the product name on a strong beat.
- Lyrics must rhyme and scan; ≈ 2 words per second. Product name ≤ 3 syllables or split naturally ("Bright-side").
- Genre matched to the audience (e.g. women 25-35 → upbeat pop-country or indie-pop). Write the style prompt as:
  genre, tempo in BPM, vocal type, instruments, mood. No artist names.
- Also write a one-paragraph visual concept and propose 2 alternatives (different genre and story) for the user to pick.
```
**Example chorus:**
```
[Chorus]
Ten seconds and I'm on the bright side,
café cup, without the price tag lie,
pour it over ice, I'm out the door,
I don't line up for lattes anymore.
```
Style: `"upbeat indie-pop, 118 BPM, bright female lead vocal, claps, acoustic guitar, warm synth bass, feel-good, radio-ready"`.

## Step 3 Storyboard (after the song exists)
1. Transcribe the song (STT with word timestamps). Detect the beat grid (BPM → cut points every 2 or 4 bars).
2. Assign shots: **1 to 2 singing shots** (usually the first chorus line, and optionally the last), 4 to 6 s each.
   Everything else is B-roll cut on the downbeats and showing what the lyric says.
3. Shot duration snaps to the beat: e.g. 118 BPM → 1 bar = 2.03 s, so shots of 4.1 s or 6.1 s.

## Step 4 to 5 Cast and stills
Default style lock (3D animated; can switch to claymation, paper or 2D):
```
Stylised 3D animated feature-film look, soft global illumination, expressive oversized eyes, rounded appealing
shapes, rich saturated colour, subsurface skin scattering, cinematic depth of field.
```
The lead singer gets a face plate and sheet. Their face must have a **clearly visible mouth** (no beards covering the lips, no hands near the face).

## Step 6 Audio: song generation
1. Generate with ElevenLabs Music (or Suno) from the style prompt + lyrics, length = target + 2 s.
2. Generate 2 to 3 takes. Pick the one where **the product name is clearly audible** and the hook is catchy.
3. Transcribe it. If the transcript misses the product name, regenerate; the word is not clear enough.
4. Cut the song segments for the singing shots (these become `@audio1` for lip-sync).

## Step 7 Examples
**Singing shot (lip-sync, 4 s)**: `@image1` lead sheet, `@image2` location, `@audio1` song segment.
```
[style lock] @image1 is Mia: keep her exact design, hair and yellow raincoat. @image2 is a sunny city
sidewalk outside a café with a long queue.
First frame: medium shot, Mia walks past the queue toward camera holding an iced coffee.
0-4 s: she sings the line in @audio1, mouth shapes following every sung syllable, big smile, she raises the cup
on the word "bright". The camera tracks backward in front of her.
Audio: only the song from @audio1. No on-screen text, no watermark.
```
**B-roll (no lip-sync, 4 s):** "[style lock] … close-up: the Brightside bottle (keep its exact shape and label)
pours over ice in slow motion, sunlight sparkles through the amber glass. Audio: no speech, no music."

**Common failures:** mouth out of sync on fast lyrics (choose a slower line for the singing shot); characters
sing in B-roll shots (add "mouths closed, not singing").

## Step 10 Cut
The song is the only audio, with no VO and no extra music. Cut on downbeats (within 2 frames). Captions: lyric
captions in Bold, word-by-word, synced to the transcript, middle position. Last chorus line over the product shot + offer card.

## Done when
- [ ] product name clearly sung  - [ ] lyrics rhyme and tell the story  - [ ] singing shots in sync  - [ ] every cut on the beat
