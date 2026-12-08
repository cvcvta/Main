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
} as const;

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
