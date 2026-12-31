/* kit.js: what both films share on top of stage.js: fonts and Mo's art, the camera rig, captions, icons, Mo's performance. */
'use strict';
const INK = '#111115', SIDE = '#34323E', LIME = '#E9FC9A', LIME_E = '#C9DE6E', LIME_INK = '#2A3410', VIOLET = '#623AEC';
const T0 = i => VO[i][1], T1 = i => VO[i][2];
const Q = new URLSearchParams(location.search), SC = +(Q.get('scale') || (Q.has('render') ? 1 : .5));
const cues = [], sfx = (t, kind, g = 1, p = 0) => cues.push({ t: +t.toFixed(3), kind, g, p });
const loadImg = async src => { const im = new Image(); im.src = src; await im.decode(); return createImageBitmap(im); };
async function openStage() {
  for (const w of [500, 550, 600, 650, 700, 750, 760, 800]) await document.fonts.load(w + ' 40px Inter', 'personaos 0123');
  const S = new Stage(document.getElementById('c'), { W: 1080 * SC, H: 1920 * SC }); S.moTex = S.tex(await loadImg('../mm2/assets/mo-body.png')); return S;
}
/* the camera: every channel is its own track, so a pan can already be settling while the push is still building */
function rig(v) {
  const C = {}; for (const k of ['x', 'y', 'z', 'd', 'yaw', 'pitch', 'roll', 'fx', 'fy', 'fz', 'A']) C[k] = track(v[k] ?? { d: 1, A: 16, fz: 20 }[k] ?? 0);
  const LAG = { yaw: .05, pitch: .03, roll: .08, d: 0, x: 0, y: 0, A: 0, z: 0, fx: 0, fy: 0, fz: 0 };
  C.move = (t, dur, to, e = E.glide, lag = 1) => { for (const k in to) C[k].to(t + (LAG[k] || 0) * lag * dur, dur, to[k], e); return C; };
  return C;
}
/* the whip: most of the distance goes by in a third of the move, then a long settle */
const whip = beta(4, 8);
/* a landing with weight: the camera takes a small knock and recovers. hits: [time, strength] */
function knock(C, hits) {
  const w = t => hits.reduce((s, [a, k]) => { const u = t - a; return u > 0 && u < .7 ? s + k * Math.exp(-7.5 * u) * Math.sin(2 * Math.PI * 4.2 * u) * Math.min(1, u / .03) : s; }, 0), { d, pitch, roll } = C;
  return { ...C, d: t => d(t) * (1 - .016 * w(t)), pitch: t => pitch(t) + 1.1 * w(t), roll: t => roll(t) + .45 * w(t) };
}
/* arrivals. drop: comes down onto the page out of the lens blur. rise: comes up through the page. */
const drop = (t, z0 = 420, z1 = 3, dur = .62) => ({ z: track(z0).to(t, dur, z1, E.settle), a: track(0).to(t, dur * .42, 1, E.soft), on: [t, 1e9] });
const rise = (t, th, dur = .55, z1 = 0) => ({ z: track(-th - 3).to(t, dur, z1, E.settle), on: [t, 1e9] });
function put(p, o) { for (const q of Array.isArray(p) ? p : [p]) Object.assign(q, o); return p; }
/* a caption line whose words land as they are heard */
function caption(S, st, text, idx, top, o = {}) {
  return S.text(text, { size: o.size || 64, weight: o.weight || 600, ls: -.028, lh: 74, cx: st[0] + 540, top: st[1] + top, split: 'word', th: 5, side: SIDE, den: 2.2, ...o })
    .map((p, k) => put(p, { ...drop(T0(idx[k]) - .2, o.z0 || 320), vi: idx[k] }));
}
const mid = p => (p.left + p.right + .05 * p.oSize) / 2;
/* big words stand on the page letter by letter; Mo takes the place of the letter o */
function bigWord(S, st, text, top, size, o = {}) {
  const L = S.text(text, { size, weight: 760, ls: -.05, cx: st[0] + 540, top: st[1] + top, split: 'char', th: size * .13, side: SIDE, gloss: .10, den: Math.min(2, 420 / size + .5), ...o });
  L.forEach(p => { p.oSize = size; }); L.oAt = i => ({ x: mid(L[i]), y: st[1] + top + .591 * size, r: .31 * size }); return L;
}
const path = (c, d, s, fill, stroke, w) => { c.save(); c.scale(s, s); const p = new Path2D(d); if (fill) { c.fillStyle = fill; c.fill(p); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(p); } c.restore(); };
const rr = (c, x, y, w, h, r, fill, stroke, lw) => { c.beginPath(); c.roundRect(x, y, w, h, r); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); } };
const circ = (c, x, y, r, fill, stroke, lw) => { c.beginPath(); c.arc(x, y, r, 0, 7); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); } };
const type = (c, s, x, y, size, weight, color, ls = -.02, align = 'left') => { c.font = `${weight} ${size}px Inter`; c.letterSpacing = ls * size + 'px'; c.fillStyle = color; c.textAlign = 'left'; const w = c.measureText(s).width; c.fillText(s, align === 'center' ? x - w / 2 : align === 'right' ? x - w : x, y); return w; };
const CHECK = 'M5 12.5l4.5 4.5L19 7.5', BULB = 'M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5M9 18h6M10 22h4';
const logo = { g(c, s) { [['#FFC107', 'M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 13 4 4 13 4 24s9 20 20 20 20-9 20-20c0-1.3-.1-2.4-.4-3.5z'], ['#FF3D00', 'M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z'], ['#4CAF50', 'M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z'], ['#1976D2', 'M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z']].forEach(([f, d]) => path(c, d, s / 48, f)); },
  f(c, s) { circ(c, s / 2, s / 2, s * 20 / 48, '#1877F2'); path(c, 'M26.6 44V29.6h5l.8-5.9h-5.8v-3.8c0-1.7.5-2.9 2.9-2.9h3.1v-5.2c-.5-.1-2.4-.2-4.5-.2-4.5 0-7.5 2.7-7.5 7.7v4.4H15.6v5.9h5V44z', s / 48, '#fff'); },
  i(c, s) { const k = s / 48; c.save(); c.scale(k, k); const g = c.createRadialGradient(16, 46, 0, 16, 46, 48); [[0, '#FEDA75'], [.3, '#FA7E1E'], [.55, '#D62976'], [.8, '#962FBF'], [1, '#4F5BD5']].forEach(q => g.addColorStop(...q)); rr(c, 4, 4, 40, 40, 11, g); rr(c, 12, 12, 24, 24, 7, null, '#fff', 3.2); circ(c, 24, 24, 5.6, null, '#fff', 3.2); circ(c, 31.4, 16.6, 1.9, '#fff'); c.restore(); } };
const ASTROID = (() => { let d = ''; for (let k = 0; k < 360; k += 2) { const a = k * R; d += (k ? 'L' : 'M') + (Math.cos(a) ** 3).toFixed(4) + ' ' + (Math.sin(a) ** 3).toFixed(4); } return d + 'Z'; })();

/* Mo's performance: a list of legs [t0, t1, x, y, r, { arc, z, e }]. He leaves the page and lands on it (arc is how far he
   comes toward the lens); between legs he rests, touching whatever is under him. */
function performer(first, legs, { gaze, blink = [], happy = [], shake = [], life }) {
  const L = legs.map(([a, b, x, y, r, o = {}]) => ({ a, b, x, y, r, arc: 0, z: 0, e: beta(2, 2), ...o })), P0 = { x: first[0], y: first[1], r: first[2], z: first[3] || 0 };
  const gx = track(gaze[0][1]), gy = track(gaze[0][2]); gaze.slice(1).forEach(([t, x, y, d = .34]) => { gx.to(t, d, x); gy.to(t, d, y); });
  const near = (t, l, w) => l.reduce((m, b) => { const u = (t - b) / w; return u > 0 && u < 1 ? Math.max(m, Math.sin(Math.PI * u)) : m; }, 0), ss = (t, a, w) => E.soft((t - a) / w);
  return t => { if (t < life[0] || t >= life[1]) return null; let c = P0, o = null, hit = 0;
    for (const l of L) { if (t >= l.b) { c = l; const u = (t - l.b) / .30; if (l.arc > 40 && u < 1) hit = Math.max(hit, Math.sin(Math.PI * Math.sqrt(u)) * (1 - u) * Math.min(1, l.arc / 200)); continue; } if (t > l.a) { const p = (t - l.a) / (l.b - l.a), q = l.e(p); o = { x: lerp(c.x, l.x, q), y: lerp(c.y, l.y, q), r: lerp(c.r, l.r, E.soft(p)), z: lerp(c.z, l.z, q) + l.arc * 4 * p * (1 - p) }; } break; }
    o = o || { x: c.x, y: c.y, r: c.r, z: c.z }; const br = 1 + .006 * Math.sin(t * 2.3); let g = gx(t); for (const [a, b] of shake) if (t > a && t < b) g += .8 * Math.sin(2 * Math.PI * 3.6 * (t - a)) * Math.sin(Math.PI * (t - a) / (b - a));
    let hp = 0; for (const [a, b] of happy) hp = Math.max(hp, ss(t, a, .16) * (1 - ss(t, b, .16)));
    const r = o.r * br; return { x: o.x, y: o.y, r, z: o.z + r * (1 - .10 * hit), sx: 1 + .055 * hit, sy: 1 + .055 * hit, gx: g, gy: gy(t), blink: near(t, blink, .17), happy: hp, sh: 1 }; };
}
function playInBrowser(F) { if (Q.has('render')) return; const S = F.stage; S.setSamples(4); const t0 = performance.now(); (function go() { S.render(((performance.now() - t0) / 1000) % F.dur, { fps: 60 }); requestAnimationFrame(go); })(); }
