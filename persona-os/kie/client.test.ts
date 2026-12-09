// Run: node --experimental-strip-types --test persona-os/kie/client.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { KieClient, KieError } from "./client.ts";
import { clipSeconds, dramaClipInput, i2vInput, imageInput, lipsyncInput, pickDuration, songBody, speechWindow, stillInput, ttsInput } from "./models.ts";

function fakeFetch(responses: Array<{ status?: number; json: any }>, calls: any[]) {
  return async (url: string, init?: any) => {
    calls.push({ url, ...init });
    const r = responses.shift()!;
    return { ok: (r.status ?? 200) < 400, status: r.status ?? 200, json: async () => r.json };
  };
}
const noSleep = async () => {};

test("createTask sends model, input, callback and bearer auth", async () => {
  const calls: any[] = [];
  const c = new KieClient("k", "https://api.kie.ai", fakeFetch([{ json: { code: 200, data: { taskId: "t1" } } }], calls), noSleep);
  const id = await c.createTask(imageInput({ prompt: "p", refs: ["a", "b"], aspect: "9:16" }), "https://x/cb");
  assert.equal(id, "t1");
  assert.equal(calls[0].url, "https://api.kie.ai/api/v1/jobs/createTask");
  assert.equal(calls[0].headers.Authorization, "Bearer k");
  const body = JSON.parse(calls[0].body);
  assert.equal(body.callBackUrl, "https://x/cb");
  assert.deepEqual(body.input.image_input, ["a", "b"]);
});

test("waitForTask polls until success and parses resultJson string", async () => {
  const calls: any[] = [];
  const c = new KieClient("k", "https://api.kie.ai", fakeFetch([
    { json: { code: 200, data: { state: "generating" } } },
    { json: { code: 200, data: { state: "success", resultJson: JSON.stringify({ resultUrls: ["https://r/1.mp4"] }) } } },
  ], calls), noSleep);
  const t = await c.waitForTask("t1", { intervalMs: 0 });
  assert.deepEqual(t.resultUrls, ["https://r/1.mp4"]);
  assert.equal(calls.length, 2);
});

test("failed task throws with its message", async () => {
  const c = new KieClient("k", "https://api.kie.ai", fakeFetch([{ json: { code: 200, data: { state: "fail", failCode: "500", failMsg: "content" } } }], []), noSleep);
  await assert.rejects(c.waitForTask("t1"), /failed: 500 content/);
});

test("rejected request (non-200 code) is not retried", async () => {
  const calls: any[] = [];
  const c = new KieClient("k", "https://api.kie.ai", fakeFetch([{ json: { code: 402, msg: "insufficient credits" } }], calls), noSleep);
  await assert.rejects(c.credits(), (e: any) => e instanceof KieError && e.code === 402);
  assert.equal(calls.length, 1);
});

test("5xx is retried", async () => {
  const calls: any[] = [];
  const c = new KieClient("k", "https://api.kie.ai", fakeFetch([{ status: 502, json: {} }, { json: { code: 200, data: 1234 } }], calls), noSleep);
  assert.equal(await c.credits(), 1234);
  assert.equal(calls.length, 2);
});

test("builders", () => {
  assert.throws(() => imageInput({ prompt: "p", refs: ["1", "2", "3", "4", "5"], aspect: "9:16" }));
  assert.equal(pickDuration(6.2, [5, 10]), 10);
  assert.equal(pickDuration(4, [5, 10]), 5);
  assert.equal(pickDuration(14, [5, 10]), 10);
  assert.equal(i2vInput({ startFrameUrl: "f", prompt: "p", seconds: 4 }).input.duration, "5");
  assert.equal(lipsyncInput({ startFrameUrl: "f", audioUrl: "a", prompt: "p" }).input.audio_url, "a");
  const t = ttsInput({ text: "hi", voice: "Sarah", style: "ugc" });
  assert.equal(t.input.timestamps, true);
  assert.equal(t.input.speed, 1.05);
  const s = songBody({ title: "t", style: "pop", instrumental: true, vocalGender: "f", callBackUrl: "c" });
  assert.equal(s.prompt, "");
  assert.equal("vocalGender" in s, false);
});

test("drama clip: scoped refs, black clip, voices, limits", () => {
  const prompt = "Use @Image1 only for the kitchen. Ignore the reference video entirely.";
  const job = dramaClipInput({ prompt, images: ["k", "m", "j"], voices: ["vm", "vj"], blackClipUrl: "black", seconds: 13.9 });
  assert.equal(job.model, "bytedance/seedance-2-5");
  assert.deepEqual(job.input.reference_video_urls, ["black"]);
  assert.equal(job.input.duration, 14);
  assert.equal(job.input.resolution, "720p");
  assert.equal(job.input.generate_audio, true);
  assert.throws(() => dramaClipInput({ prompt, images: ["1", "2", "3", "4", "5", "6"], voices: [], blackClipUrl: "b", seconds: 10 }));
  assert.throws(() => dramaClipInput({ prompt, images: ["1"], voices: ["a", "b", "c"], blackClipUrl: "b", seconds: 10 }));
  assert.throws(() => dramaClipInput({ prompt: "no ignore line", images: ["1"], voices: [], blackClipUrl: "b", seconds: 10 }));
  assert.throws(() => dramaClipInput({ prompt, images: ["1"], voices: [], blackClipUrl: "b", seconds: 31 }));
});

test("drama timing rules and stills", () => {
  assert.equal(clipSeconds(11.9), 14);
  assert.equal(speechWindow("Two hundred and ten dollars. On coffee. In one month."), 3.8);
  assert.equal(stillInput({ prompt: "p", aspect: "3:4" }).model, "gpt-image-2-text-to-image");
  const sheet = stillInput({ prompt: "p", aspect: "16:9", refs: ["face", "outfit"] });
  assert.equal(sheet.model, "gpt-image-2-image-to-image");
  assert.deepEqual(sheet.input.input_urls, ["face", "outfit"]);
  assert.throws(() => stillInput({ prompt: "p", aspect: "16:9", refs: ["1", "2", "3", "4"] }));
});
