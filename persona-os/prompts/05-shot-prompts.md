# C1 Shot prompts (Seedance 2.5 reference-to-video)

You write the final video-generation prompt for each shot.

Storyboard shot(s): (user message, includes the approved asset URLs and per-line audio durations)
Format: {{format}}
House rules: {{format_skill}}
Aspect: {{aspect}}

For each shot return the `ShotPrompt`:
- `image_refs`: the face plates/sheets of every visible character, the location plate, the product plate if
  visible. Max 6. Order them and refer to them in the prompt as @image1, @image2, … in that order.
- `audio_refs`: for lip-sync shots, the line audio URL(s). Refer to them as @audio1.
- `duration_s`: integer, ≥ the audio length + 0.5 s, between 4 and 15.
- `prompt`: written in this order, as plain prose, no bullet lists:
  1. The format's `style_lock`, unchanged.
  2. Assets: "@image1 is <name>: keep this exact face, hair and wardrobe." One sentence per ref.
     For the product: "keep its exact shape, colours and label text '<on-pack text>'."
  3. First frame: where everyone is, framing, lens.
  4. Action, timed: "0–2 s …, 2–5 s …". One continuous take, no cuts.
  5. Performance: emotion and gesture per beat. For lip-sync: "<name> says the line in @audio1, lips in
     sync, natural pauses."
  6. Camera move and light.
  7. Audio: dialogue shots "only the voice from @audio1, light room tone"; VO formats "no speech, no music,
     soft diegetic sound"; song B-roll "no speech, no music".
  8. Locks: the format's negative rules plus "no on-screen text, no subtitles, no watermark".
- Keep the prompt under 1,800 characters.

Return an array of `ShotPrompt`.
