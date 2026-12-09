// Every Kie model the Ad Studio calls, in one place.
// [verify] Confirm each `model` string, input field name, allowed value and credit price on its Kie market page
// before going live. Builders return the exact `input` object sent to createTask.

export type Aspect = "9:16" | "4:5" | "1:1" | "16:9";

export const KIE_MODELS = {
  image: { model: "nano-banana-pro", credits: null as number | null },           // step 5 + 7a
  imageFallback: { model: "google/nano-banana-edit", credits: null as number | null },
  lipsync: { model: "kling/ai-avatar-pro", credits: null as number | null },      // talk + sing shots
  lipsyncFallback: { model: "infinitalk/from-audio", credits: null as number | null },
  i2v: { model: "kling-2.6/image-to-video", durations: [5, 10], credits: null as number | null }, // action shots
  i2vStylised: { model: "bytedance/v1-pro-image-to-video", durations: [5, 10], credits: null as number | null },
  tts: { model: "elevenlabs/text-to-speech-multilingual-v2", credits: null as number | null },
  stt: { model: "elevenlabs/speech-to-text", credits: null as number | null },
  sfx: { model: "elevenlabs/sound-effect-v2", credits: null as number | null },
  isolate: { model: "elevenlabs/audio-isolation", credits: null as number | null },
  song: { model: "V5" }, // Suno, separate endpoint
  // Drama (workflows/drama-kie.md): multi-shot clips with native speech, refs scoped as @Image1.. / @Audio1..
  dramaClip: { model: "bytedance/seedance-2-5", maxSeconds: 30, maxImages: 5, maxAudio: 2, credits: null as number | null },
  stillT2I: { model: "gpt-image-2-text-to-image", credits: null as number | null },  // faces, outfits, locations
  stillI2I: { model: "gpt-image-2-image-to-image", maxRefs: 3, credits: null as number | null }, // sheets, angles
} as const;

/** Drama pictures: gpt-image-2. With refs it uses the image-to-image model (max 3 refs). */
export function stillInput(p: { prompt: string; aspect: Aspect | "3:4"; refs?: string[] }) {
  const refs = p.refs ?? [];
  if (refs.length > KIE_MODELS.stillI2I.maxRefs) throw new Error("max 3 reference images for image-to-image");
  return refs.length
    ? { model: KIE_MODELS.stillI2I.model, input: { prompt: p.prompt, aspect_ratio: p.aspect, resolution: "2K", input_urls: refs } }
    : { model: KIE_MODELS.stillT2I.model, input: { prompt: p.prompt, aspect_ratio: p.aspect, resolution: "2K" } };
}

/**
 * One drama clip: one place, several shots, characters speaking in it.
 * images: location first, then character sheets, then props, in the order the prompt names @Image1..@Image5.
 * voices: one sample per speaker, each character always in the same @Audio slot for the whole film.
 * blackClipUrl: the 2 s black 9:16 clip; the prompt must say "Ignore the reference video entirely".
 */
export function dramaClipInput(p: {
  prompt: string; images: string[]; voices: string[]; blackClipUrl: string; seconds: number;
  aspect?: Aspect; resolution?: "720p" | "480p";
}) {
  const m = KIE_MODELS.dramaClip;
  if (p.images.length < 1 || p.images.length > m.maxImages) throw new Error("a drama clip takes 1 to 5 reference images");
  if (p.voices.length > m.maxAudio) throw new Error("a drama clip takes at most 2 voice samples");
  if (!p.blackClipUrl) throw new Error("always pass the 2 s black reference clip");
  if (!/Ignore the reference video entirely/.test(p.prompt)) throw new Error('prompt must say "Ignore the reference video entirely"');
  const seconds = Math.ceil(p.seconds);
  if (seconds < 4 || seconds > m.maxSeconds) throw new Error("a drama clip is 4 to 30 seconds");
  return {
    model: m.model,
    input: {
      prompt: p.prompt,
      reference_image_urls: p.images,
      reference_audio_urls: p.voices,
      reference_video_urls: [p.blackClipUrl],
      duration: seconds,
      resolution: p.resolution ?? "720p",
      aspect_ratio: p.aspect ?? "9:16",
      generate_audio: true,
    },
  };
}

/** Clip length rule: the last line's end + 2 s, rounded up. */
export function clipSeconds(lastLineEnd: number): number {
  return Math.ceil(lastLineEnd + 2);
}

/** Speech window rule: words / 3 + 0.5 s at most. */
export function speechWindow(line: string): number {
  const words = line.trim().split(/\s+/).filter(Boolean).length;
  return Math.round((words / 3 + 0.5) * 10) / 10;
}

/** Step 5 plates and step 7a start frames. Max 4 refs (KIE.md 4.1). */
export function imageInput(p: { prompt: string; refs: string[]; aspect: Aspect | "3:4"; resolution?: "1K" | "2K" | "4K" }) {
  if (p.refs.length > 4) throw new Error("max 4 reference images per frame");
  return {
    model: KIE_MODELS.image.model,
    input: { prompt: p.prompt, image_input: p.refs, aspect_ratio: p.aspect, resolution: p.resolution ?? "2K", output_format: "png" },
  };
}

/** Talking or singing shot: start frame + exact line audio. */
export function lipsyncInput(p: { startFrameUrl: string; audioUrl: string; prompt: string }) {
  return {
    model: KIE_MODELS.lipsync.model,
    input: { image_url: p.startFrameUrl, audio_url: p.audioUrl, prompt: p.prompt },
  };
}

/** Rounds a storyboard length up to a duration the model allows; trim in the cut. */
export function pickDuration(seconds: number, allowed: readonly number[]): number {
  const ok = [...allowed].sort((a, b) => a - b).find((d) => d >= seconds);
  return ok ?? Math.max(...allowed);
}

/** Action or insert shot: start frame + motion prompt. */
export function i2vInput(p: { startFrameUrl: string; prompt: string; seconds: number; stylised?: boolean; sound?: boolean }) {
  const m = p.stylised ? KIE_MODELS.i2vStylised : KIE_MODELS.i2v;
  const duration = String(pickDuration(p.seconds, m.durations));
  const input: Record<string, unknown> = p.stylised
    ? { prompt: p.prompt, image_url: p.startFrameUrl, duration, resolution: "720p" }
    : { prompt: p.prompt, image_urls: [p.startFrameUrl], duration, sound: p.sound ?? false };
  return { model: m.model, input };
}

export type VoiceStyle = "dialogue" | "ugc" | "narrator" | "flat";
const VOICE_SETTINGS: Record<VoiceStyle, { stability: number; similarity_boost: number; style: number; speed: number }> = {
  dialogue: { stability: 0.4, similarity_boost: 0.75, style: 0.4, speed: 1.0 },
  ugc: { stability: 0.35, similarity_boost: 0.75, style: 0.3, speed: 1.05 },
  narrator: { stability: 0.6, similarity_boost: 0.75, style: 0.2, speed: 1.0 },
  flat: { stability: 0.7, similarity_boost: 0.75, style: 0.0, speed: 1.0 },
};

/** One line of dialogue or the whole VO. Always with timestamps (captions + word check). */
export function ttsInput(p: { text: string; voice: string; style: VoiceStyle; previousText?: string; nextText?: string; language?: string }) {
  return {
    model: KIE_MODELS.tts.model,
    input: {
      text: p.text, voice: p.voice, ...VOICE_SETTINGS[p.style], timestamps: true,
      previous_text: p.previousText ?? "", next_text: p.nextText ?? "", language_code: p.language ?? "en",
    },
  };
}

export function sttInput(p: { audioUrl: string; language?: string; diarize?: boolean }) {
  return { model: KIE_MODELS.stt.model, input: { audio_url: p.audioUrl, language_code: p.language ?? "en", diarize: p.diarize ?? false, tag_audio_events: false } };
}

export function sfxInput(p: { text: string; seconds: number }) {
  return { model: KIE_MODELS.sfx.model, input: { text: p.text, duration_seconds: p.seconds, prompt_influence: 0.4, loop: false } };
}

/** Suno body for POST /api/v1/generate. */
export function songBody(p: { title: string; style: string; lyrics?: string; instrumental?: boolean; vocalGender?: "f" | "m"; callBackUrl: string }) {
  return {
    customMode: true, instrumental: p.instrumental ?? false, model: KIE_MODELS.song.model,
    title: p.title, style: p.style, prompt: p.instrumental ? "" : (p.lyrics ?? ""),
    ...(p.vocalGender && !p.instrumental ? { vocalGender: p.vocalGender } : {}),
    callBackUrl: p.callBackUrl,
  };
}
