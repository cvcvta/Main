// render.mjs: shoots a film page frame by frame. The page exposes window.FILM = { dur, fps, stage } after window.__ready.
//   node render.mjs film.html --still 1.2,3.4 outDir [--n 16]            PNG stills
//   node render.mjs film.html out.mp4 [--n 24] [--fps 60] [--from s] [--to s] [--scale .5] [--jobs 2] [--audio a.wav] [--crf 16]
//   --shutter .75 is the open part of a frame; --most 48 lets fast frames average up to 48 renders (--n is the floor)
// Frames are averaged in the page (motion blur, lens blur and soft shadows are one exposure) and streamed to ffmpeg.
import { createRequire } from 'node:module';
import { spawn, execSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.dirname(HERE);
const a = process.argv.slice(2), opt = {}, pos = []; for (let i = 0; i < a.length; i++) a[i].startsWith('--') ? opt[a[i].slice(2)] = a[++i] : pos.push(a[i]);
const N = +(opt.n || 24), scale = +(opt.scale || 1), jobs = +(opt.jobs || 1);
// Mesa's software GPU (apt: mesa-vulkan-drivers) is about ten times faster than Chromium's built-in one; use it when it is there.
const ICD = '/usr/share/vulkan/icd.d/lvp_icd.json', chrome = process.env.CHROME_PATH || ['/opt/pw-browsers/chromium', '/usr/bin/google-chrome', '/usr/bin/chromium'].find(f => fs.existsSync(f));
const GPU = opt.gpu === 'host' ? { headless: false, args: ['--headless=new'] } : fs.existsSync(ICD) && chrome ? (Object.assign(process.env, { VK_ICD_FILENAMES: ICD, VK_DRIVER_FILES: ICD, CHROMIUM_FULL_AS_SHIPPED: '1' }), { headless: false, executablePath: chrome, args: ['--headless=new', '--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--ignore-gpu-blocklist', '--disable-gpu-sandbox'] })
  : { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] };
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2', '.json': 'application/json' }, sinks = {};
const srv = http.createServer((q, r) => { const u = new URL(q.url, 'http://x');
  if (q.method === 'POST') { const b = []; q.on('data', d => b.push(d)); q.on('end', async () => { await sinks[u.searchParams.get('k')](Buffer.concat(b)); r.end('ok'); }); return; }
  const f = path.join(ROOT, decodeURIComponent(u.pathname)); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', TYPES[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const base = `http://127.0.0.1:${srv.address().port}/${path.relative(ROOT, path.resolve(pos[0]))}`;
async function open() { const b = await pw.chromium.launch(GPU), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('page:', e.message)); p.on('console', m => m.type() === 'error' && console.error('console:', m.text())); await p.goto(`${base}?render&n=${N}&scale=${scale}`); await p.evaluate(() => window.__ready); const info = await p.evaluate(n => { FILM.stage.setSamples(n); return { dur: FILM.dur, fps: FILM.fps, W: FILM.stage.W, H: FILM.stage.H, cues: FILM.cues || [] }; }, N); return { b, p, info }; }
const shot = (p, t, i, k, fps) => p.evaluate(async ([t, i, k, fps, shutter, most]) => { FILM.stage.render(t, { seed: i, fps, shutter, most }); const s = FILM.stage, buf = window.__b || (window.__b = new Uint8Array(s.W * s.H * 4)); s.read(buf); await fetch('/f?k=' + k, { method: 'POST', body: buf }); }, [t, i, k, fps, +(opt.shutter || .5), +(opt.most || 0)]);
const ff = (args) => { const c = spawn('ffmpeg', ['-y', '-v', 'error', ...args], { stdio: ['pipe', 'inherit', 'inherit'] }); return { c, done: new Promise((ok, no) => c.on('close', x => x ? no(new Error('ffmpeg ' + x)) : ok())), w: b => new Promise(r => c.stdin.write(b, r)) }; };
const t0 = Date.now();
if (opt.still) { const { b, p, info } = await open(), dir = pos[1] || 'stills'; fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(path.join(dir, 'cues.json'), JSON.stringify(info.cues));
  for (const t of opt.still.split(',').map(Number)) { const f = path.join(dir, `s_${t.toFixed(2).padStart(5, '0')}.png`); const s1 = Date.now(); sinks.s = async buf => { const e = ff(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${info.W}x${info.H}`, '-i', '-', '-vf', 'vflip', '-frames:v', '1', f]); await e.w(buf); e.c.stdin.end(); await e.done; }; await shot(p, t, Math.round(t * 60), 's', +(opt.fps || info.fps)); if (opt.v) console.log(f, Date.now() - s1, 'ms'); } await b.close(); }
else { const first = await open(), { info } = first, fps = +(opt.fps || info.fps), f0 = Math.round((+opt.from || 0) * fps), f1 = Math.round(Math.min(info.dur, opt.to ? +opt.to : info.dur) * fps), out = pos[1]; fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  fs.writeFileSync(out.replace(/\.mp4$/, '.cues.json'), JSON.stringify(info.cues)); const n = f1 - f0, parts = []; let done = 0;
  await Promise.all(Array.from({ length: jobs }, async (_, j) => { const s = j ? await open() : first, a0 = f0 + Math.round(n * j / jobs), a1 = f0 + Math.round(n * (j + 1) / jobs), part = `${out}.part${j}.mp4`; parts[j] = part;
    const e = ff(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${info.W}x${info.H}`, '-r', String(fps), '-i', '-', '-vf', 'vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', opt.preset || 'medium', '-crf', opt.crf || '15', '-g', String(fps), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', part]);
    sinks[j] = b => e.w(b); for (let i = a0; i < a1; i++) { await shot(s.p, i / fps, i, j, fps); if (++done % 60 === 0) console.log(`${done}/${n}  ${((Date.now() - t0) / done).toFixed(0)} ms/frame`); } e.c.stdin.end(); await e.done; await s.b.close(); }));
  const lst = `${out}.txt`; fs.writeFileSync(lst, parts.map(p => `file '${path.resolve(p)}'`).join('\n')); const m = ff(['-f', 'concat', '-safe', '0', '-i', lst, ...(opt.audio ? ['-i', opt.audio, '-c:a', 'aac', '-b:a', '256k'] : []), '-c:v', 'copy', '-movflags', '+faststart', '-t', String(n / fps), out]); m.c.stdin.end(); await m.done; [lst, ...parts].forEach(f => fs.unlinkSync(f)); }
srv.close(); console.log('done', ((Date.now() - t0) / 1000).toFixed(1) + 's');
