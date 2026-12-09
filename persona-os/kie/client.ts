// Minimal Kie client: create, check, wait, credits, Suno. Server-side only.
// [verify] endpoint paths and response shapes against docs.kie.ai (see KIE.md section 1).

export type KieState = "waiting" | "queuing" | "generating" | "success" | "fail";
export interface KieTask { taskId: string; state: KieState; resultUrls: string[]; creditsConsumed?: number; failCode?: string; failMsg?: string; raw: unknown }

export class KieError extends Error {
  code?: number;
  body?: unknown;
  constructor(message: string, code?: number, body?: unknown) {
    super(message);
    this.code = code;
    this.body = body;
  }
}

type FetchLike = (url: string, init?: { method?: string; headers?: Record<string, string>; body?: string }) => Promise<{ ok: boolean; status: number; json(): Promise<any> }>;

export class KieClient {
  private apiKey: string;
  private baseUrl: string;
  private fetchImpl: FetchLike;
  private sleep: (ms: number) => Promise<unknown>;

  constructor(
    apiKey = process.env.KIE_API_KEY ?? "",
    baseUrl = "https://api.kie.ai",
    fetchImpl: FetchLike = fetch as unknown as FetchLike,
    sleep = (ms: number) => new Promise((r) => setTimeout(r, ms)),
  ) {
    if (!apiKey) throw new KieError("KIE_API_KEY is not set");
    this.apiKey = apiKey;
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.fetchImpl = fetchImpl;
    this.sleep = sleep;
  }

  private async call(method: "GET" | "POST", path: string, body?: unknown): Promise<any> {
    let lastErr: unknown;
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        const res = await this.fetchImpl(this.baseUrl + path, {
          method,
          headers: { Authorization: `Bearer ${this.apiKey}`, "Content-Type": "application/json" },
          body: body === undefined ? undefined : JSON.stringify(body),
        });
        if (res.status >= 500) throw new KieError(`Kie HTTP ${res.status}`, res.status);
        const json = await res.json();
        if (json?.code !== 200) throw new KieError(json?.msg ?? `Kie code ${json?.code}`, json?.code, json); // not retried
        return json.data;
      } catch (e) {
        if (e instanceof KieError && e.code !== undefined && e.code < 500) throw e; // rejected request: don't retry
        lastErr = e;
        await this.sleep(1000 * 2 ** attempt);
      }
    }
    throw lastErr;
  }

  /** Standard market models (images, lip-sync, i2v, ElevenLabs). Returns the taskId. */
  async createTask(job: { model: string; input: Record<string, unknown> }, callBackUrl?: string): Promise<string> {
    const data = await this.call("POST", "/api/v1/jobs/createTask", { ...job, ...(callBackUrl ? { callBackUrl } : {}) });
    return data.taskId;
  }

  async getTask(taskId: string): Promise<KieTask> {
    const d = await this.call("GET", `/api/v1/jobs/recordInfo?taskId=${encodeURIComponent(taskId)}`);
    let resultUrls: string[] = [];
    if (d.resultJson) {
      const parsed = typeof d.resultJson === "string" ? JSON.parse(d.resultJson) : d.resultJson;
      resultUrls = parsed.resultUrls ?? [];
    }
    return { taskId, state: d.state, resultUrls, creditsConsumed: d.creditsConsumed ?? undefined, failCode: d.failCode ?? undefined, failMsg: d.failMsg ?? undefined, raw: d };
  }

  /** Polling fallback for when the webhook is late. Throws on fail. */
  async waitForTask(taskId: string, { intervalMs = 5000, timeoutMs = 20 * 60_000 } = {}): Promise<KieTask> {
    const start = Date.now();
    for (;;) {
      const t = await this.getTask(taskId);
      if (t.state === "success") return t;
      if (t.state === "fail") throw new KieError(`task ${taskId} failed: ${t.failCode ?? ""} ${t.failMsg ?? ""}`.trim(), undefined, t.raw);
      if (Date.now() - start > timeoutMs) throw new KieError(`task ${taskId} timed out`);
      await this.sleep(intervalMs);
    }
  }

  async credits(): Promise<number> {
    return Number(await this.call("GET", "/api/v1/chat/credit"));
  }

  /** Suno song or music bed. Returns the taskId. */
  async createSong(body: Record<string, unknown>): Promise<string> {
    return (await this.call("POST", "/api/v1/generate", body)).taskId;
  }

  async getSong(taskId: string): Promise<{ status: string; tracks: { id: string; audioUrl: string; duration: number }[] }> {
    const d = await this.call("GET", `/api/v1/generate/record-info?taskId=${encodeURIComponent(taskId)}`);
    const tracks = (d.response?.sunoData ?? []).map((t: any) => ({ id: t.id, audioUrl: t.audioUrl, duration: t.duration }));
    return { status: d.status, tracks };
  }

  async songWordTimings(taskId: string, audioId: string): Promise<{ word: string; startS: number; endS: number }[]> {
    const d = await this.call("POST", "/api/v1/generate/get-timestamped-lyrics", { taskId, audioId });
    return d.alignedWords ?? [];
  }
}
