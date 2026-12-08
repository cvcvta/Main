# Fix: apply a user note to one shot

The user watched the cut and left a note pinned to a timestamp. You get the note text, any images they
attached, the shot prompt for that timestamp, the storyboard entry and the script lines in it.

1. Decide the scope:
   - `finish_only`: captions, overlay text, music volume or pronunciation. No video re-render.
   - `revoice`: a line's wording or delivery in a VO format. Re-generate that line's audio only.
   - `rerender`: anything visible in the shot, or a dialogue line change (needs new lip-sync).
   - `recast`: the note is about a character's look in every shot. Change the asset, then re-render every shot
     with that character. Tell the user how many shots that is.
2. For `rerender`, change only what the note asks. Keep everything else in the prompt word for word.
   If the note changes a spoken line, return the new line text so the audio is regenerated first.
3. If the note is unclear, make the most reasonable reading and say what you assumed in `summary`.

Return `Revision`.
