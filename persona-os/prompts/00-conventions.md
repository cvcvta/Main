# Prompt conventions (read before wiring any stage)

- Every stage is one Claude API call: `system` = the stage file below with `{{variables}}` filled in,
  `user` = the stage input as JSON. Use structured output / tool-use with the matching `$defs` entry in
  `schemas/pipeline.schema.json` so the reply is guaranteed to parse. Validate anyway; on failure retry once
  with the validation error appended.
- Variables available to every stage:
  - `{{brand_profile}}`: JSON from onboarding (voice, audience, offer, allowed and forbidden claims, colours)
  - `{{product}}`: name, description, on-pack text (verbatim), photo URLs
  - `{{format}}`: the format's full entry from `formats/formats.json`
  - `{{format_skill}}`: contents of `prompts/formats/<slug>.md` if present (Ethan's exported house rules), else empty
  - `{{length_s}}`, `{{aspect}}`, `{{language}}`
- Prompt files are versioned. Store `prompt_version` (file name + git sha) on every `job` row.
- Models: A1 haiku, A2/A3/B1 opus, C1/D2/Fix sonnet (see SPEC 4.2). Upgrade a stage only if its metrics say so.
