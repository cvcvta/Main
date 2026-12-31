/* "Mo is the o", one take. The layouts are mm2/index.html's, each laid out at its own place on one sheet of paper;
   a single camera travels between them, following Mo. Times come from the voiceover (../mm2/vo-words.js). */
'use strict';
window.__ready = (async () => {
const S = await openStage(), DUR = 27.6, END = T1(64);
// where each layout lives on the page (top left corner of its 1080 x 1920 frame)
const A = [0, 0], B1 = [1560, -160], B2 = [1560, 1330], C1 = [3260, 1330], C2 = [3260, 2780], D1 = [1560, 3700], D2 = [1560, 5120], D3 = [60, 5120], E1 = [60, 7000], E2 = [1560, 7000], F1 = [1560, 8400], G = [3060, 8400];
const gone = (list, t, d = .4) => list.flat(Infinity).forEach(p => { const a0 = p.a; p.a = q => ev(a0, q) * (1 - E.soft((q - t) / d)); p.on = [p.on ? p.on[0] : -1, t + d]; });

/* ---------- A · "money" leaves for overseas, letter by letter, past the lens; its o stays ---------- */
const a1 = caption(S, A, 'Stop wasting your', [0, 1, 2], 640); a1.forEach((p, k) => put(p, { z: track(k ? 300 : 120).to(T0(k) - .26, .6, 3, E.settle), on: [k ? T0(k) - .26 : -1, 9], a: k ? track(0).to(T0(k) - .26, .25, 1, E.soft) : 1 }));
const a2 = caption(S, A, 'on overseas agencies.', [4, 5, 6], 1010);
const money = bigWord(S, A, 'money', 720, 260); money.forEach((p, i) => put(p, rise(T0(3) - .20 + i * .03, p.th, .5)));
sfx(T0(3) - .04, 'stamp', .35); sfx(1.05, 'cash', .4);
[[4, 1.40], [3, 1.54], [2, 1.68], [0, 1.84]].forEach(([i, t], k) => { const p = money[i], z0 = p.z, l = beta(3, 2), d = 1.35;
  Object.assign(p, { z: q => z0(q) + 3000 * l((q - t) / d), dx: track(0).to(t, d, [560, 0, 330, 420, 520][i], l), dy: track(0).to(t, d, -1120 - k * 40, l), rx: track(0).to(t, d, -70 - 14 * k, E.soft), ry: track(0).to(t, d, 48 + 12 * k, E.soft), rz: track(0).to(t, d, 24 + 8 * k, E.soft), on: [p.on[0], t + d] }); sfx(t + .25, 'whoosh', .24, .25); });
const o0 = money.oAt(1), WAKE = 2.92; money[1].on = [money[1].on[0], WAKE + .42];
sfx(WAKE + .05, 'bloop', .55);

/* ---------- B · "Mo", "growth" ---------- */
const M = bigWord(S, B1, 'Mo', 612, 560, { th: 58 }); put(M[0], rise(T0(8) - .62, 58, .8)); M[1].on = [99, 99]; const oM = M.oAt(1);
sfx(T0(8) - .1, 'stamp', .45);
const gr = bigWord(S, B2, 'growth', 770, 230); gr.forEach((p, i) => put(p, rise(T0(11) - .34 + i * .035, p.th, .55))); gr[2].on = [99, 99]; const oG = gr.oAt(2);
const b2 = caption(S, B2, 'agent for HVAC companies.', [12, 13, 14, 15], 1032);

/* ---------- C1 · Mo writes the ad by rolling along the line; on "runs" it runs everywhere ---------- */
const c1 = caption(S, C1, 'He writes your ads,', [16, 17, 18, 19], 600), c1b = caption(S, C1, 'runs them,', [20, 21], 674, { z0: 150 });
const WR = [T0(17) - .06, T0(19) + .14, T0(19) + .24, T0(20) + .14];
const [adl] = S.text('AC not keeping up?', { size: 84, weight: 760, ls: -.035, cx: C1[0] + 540, top: C1[1] + 820, th: 10, side: SIDE, gloss: .06 });
const [ads] = S.text('Same-day repair from local pros.', { size: 44, weight: 550, ls: -.015, cx: C1[0] + 540, top: C1[1] + 930, th: 4, side: '#6B6A74', color: '#4A4952', den: 3 });
adl.on = [WR[0] - .1, 99]; ads.on = [WR[2] - .1, 99];
for (let t = WR[0]; t < WR[3]; t += .1) sfx(t, 'key', .18, Math.round(t * 10));
const rows = ['g', 'f', 'i'].map((k, i) => { const y = C1[1] + 1080 + i * 108, t = T0(20) - .06 + i * .11, str = 'AC not keeping up?  Same-day repair from local pros.   ·   '.repeat(3);
  const lg = S.plate({ w: 72, h: 72, x: C1[0] + 106, y: y + 48, th: 12, side: '#D5D2DE', den: 2.5, draw: c => { circ(c, 36, 36, 36, '#fff'); c.translate(14, 14); logo[k](c, 44); } });
  const vw = S.plate({ w: 840, h: 96, x: C1[0] + 590, y: y + 48, th: 0, den: 1.7, pad: 4, key: q => Math.round(q * 60), draw: (c, q) => { type(c, str, -i * 140 - 330 * clamp(q - t, 0, 3), 63, 44, 650, '#2B2A33'); c.globalCompositeOperation = 'destination-in'; const g = c.createLinearGradient(0, 0, 840, 0); g.addColorStop(0, '#000'); g.addColorStop(.82, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(-4, -4, 848, 104); c.globalCompositeOperation = 'source-over'; } });
  put(lg, drop(t, 520, 0, .7)); put(vw, drop(t + .03, 520, 5, .7)); sfx(t + .1, 'toggle', .35, i); return [lg, vw]; });

/* ---------- C2 · the calendar is a grid of o's; Mo hops from slot to slot ---------- */
const c2a = caption(S, C2, 'and fills your calendar', [22, 23, 24, 25], 520), c2b = caption(S, C2, 'with booked jobs.', [26, 27, 28], 1420);
const SX = c => C2[0] + 540 + (c - 2) * 180, SY = r => C2[1] + 830 + r * 165, C2IN = T0(22) - .55, slots = [], fills = [];
['Mon', 'Tue', 'Wed', 'Thu', 'Fri'].forEach((d, c) => put(S.text(d, { size: 30, weight: 650, ls: -.02, cx: SX(c), top: C2[1] + 720, lh: 36, color: '#85858A', den: 3, z: 1 }), { on: [C2IN, 99] }).forEach(p => slots.push(p)));
for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) slots.push(S.plate({ w: 132, h: 132, x: SX(c), y: SY(r), th: 15, side: '#C2C0C9', den: 2, on: [C2IN, 99], draw: q => circ(q, 66, 66, 62.5, null, '#D9D8DC', 7) }));
const HOPS = [[0, 0, T0(23)], [1, 1, T0(23) + .19], [2, 0, T0(23) + .38], [3, 1, T0(23) + .57], [4, 0, T0(23) + .76], [2, 2, T0(27) - .02]];
const FILLS = HOPS.map(([c, r, t]) => [c, r, t, 1]); [[0, 1], [1, 0], [3, 2], [4, 1], [0, 2], [2, 1], [4, 2], [1, 3], [2, 3], [3, 3]].forEach(([c, r], i) => FILLS.push([c, r, T0(27) + .02 + i * .062, 0]));
FILLS.forEach(([c, r, t, mo], i) => { const p = S.plate({ w: 132, h: 132, x: SX(c), y: SY(r), th: 18, side: LIME_E, gloss: .03, den: 2, draw: q => { circ(q, 66, 66, 64, LIME, LIME_E, 4); q.translate(39, 39); path(q, CHECK, 54 / 24, null, LIME_INK, 3); } });
  put(p, mo ? rise(t - .04, 18, .4) : drop(t - .34, 900, 0, .66)); fills.push(p); sfx(t, 'chip', .28, i); });
const cntN = t => { let n = 0; for (const f of FILLS) if (t >= f[2]) n++; return Math.max(1, n); };
const cnt = S.plate({ w: 420, h: 80, x: C2[0] + 540, y: C2[1] + 1545, th: 16, side: LIME_E, gloss: .03, key: cntN, draw: (c, t) => { const s = cntN(t) + (cntN(t) === 1 ? ' job' : ' jobs') + ' booked'; c.font = '750 40px Inter'; c.letterSpacing = '-.8px'; const w = c.measureText('16 jobs booked').width + 118, x = 210 - w / 2; rr(c, x, 1.5, w, 77, 38.5, LIME, LIME_E, 3); c.save(); c.translate(x + 34, 21); path(c, CHECK, 38 / 24, null, LIME_INK, 3.2); c.restore(); type(c, s, x + 84, 54, 40, 750, LIME_INK); } });
put(cnt, drop(FILLS[0][2] - .1, 500, 6, .7)); const DING = T1(28) + .02; sfx(DING, 'ding', .5);
cnt.z = (z => t => z(t) + 46 * E.glide((t - DING + .1) / .3) * (1 - E.glide((t - DING - .2) / .7)))(cnt.z);

/* ---------- D1 · "Works 24/7": a ring of 24 lights up around Mo ---------- */
const d1 = caption(S, D1, 'Works', [29], 560), RC = [D1[0] + 540, D1[1] + 900], ring = [];
for (let k = 0; k < 24; k++) { const a = -Math.PI / 2 + k * Math.PI / 12, x = RC[0] + 232 * Math.cos(a), y = RC[1] + 232 * Math.sin(a), on = lerp(T0(30) - .05, T1(32) - .05, k / 23);
  ring.push(S.plate({ w: 38, h: 38, x, y, th: 12, side: '#BDBBC5', den: 3, pad: 8, on: [12.2, 99], draw: c => circ(c, 19, 19, 16.5, null, '#D3D2D7', 5) }));
  ring.push(put(S.plate({ w: 38, h: 38, x, y, th: 14, side: LIME_E, den: 3, pad: 8, draw: c => circ(c, 19, 19, 17, LIME, LIME_E, 4) }), { z: track(-15).to(on, .22, 26, E.settle).to(on + .14, .5, 2), on: [on, 99] })); if (k % 3 === 0) sfx(on, 'tick', .26); }
const n247 = bigWord(S, D1, '24/7,', 1200, 230); n247.forEach((p, i) => put(p, drop(T0(30) - .26 + i * .05, 760, 0, .66)));

/* ---------- D2 · "raise" comes up; Mo sits on it until it sinks ---------- */
const d2 = caption(S, D2, 'never asks for a', [33, 34, 35, 36], 520), SIT = T0(37) + .16;
const raise = bigWord(S, D2, 'raise', 860, 260); raise.forEach((p, i) => put(p, { ...rise(T0(37) - .30 + i * .03, p.th, .5), dy: track(0).to(SIT, .34, 70, E.settle).to(SIT + .34, .44, 87, E.soft) })); sfx(SIT, 'stamp', .4);
const topR = D2[1] + 860 + (.864 - .546) * 260;

/* ---------- D3 · ideas stream out from behind Mo, some of them right past the lens ---------- */
const ideas = bigWord(S, D3, 'ideas.', 690, 240); ideas.forEach((p, i) => put(p, drop(T0(42) - .28 + i * .03, 700, 0, .62)));
const IDEAS = ['Summer tune-up promo', '5 signs your AC is failing', 'Before & after: new furnace', 'Heat pump rebate explainer', 'Thermostat meme', 'Holiday heating check', 'Filter reminder email', 'Review reel', 'Duct cleaning myths', 'Winter prep checklist', 'Tech spotlight: Ray', 'AC vs heat pump', 'First cold snap post', 'Maintenance plan promo', 'Smart thermostat tips', 'Emergency line reminder'];
const MD3 = [D3[0] + 540, D3[1] + 1260], pills = [];
for (let k = 0, t = T0(39) - .12; k < 16; k++, t += .112) { const side = k % 2 ? 1 : -1, lane = [-128, -64, 0, 64, 128][[0, 2, 4, 1, 3][((k >> 1) + (side > 0 ? 2 : 0)) % 5]], near = [40, 420, 160, 760, 250, 90, 560, 330][(k * 3) % 8], d = 1.75, e = beta(1, 2);
  const w = S.measure(IDEAS[k], { size: 30, weight: 650, ls: 0 }) + 94;
  pills.push(S.plate({ w, h: 62, den: 2.4, th: 8, side: '#D2CEDF', x: MD3[0], y: MD3[1] + lane, dx: track(0).to(t, d, side * (900 + near * .1), beta(2, 2)), dy: track(0).to(t, d, lane * .5 - 20, E.soft), z: track(24).to(t, d, near + 60, E.glide), ry: track(side * 34).to(t, d, side * -14, E.soft), rz: track(0).to(t, d, side * (lane / 128) * 4, E.soft), s: track(.4).to(t, .55, 1, E.settle), on: [t, t + d],
    draw: c => { rr(c, 0, 0, w, 62, 31, '#fff'); c.save(); c.translate(26, 15); path(c, BULB, 32 / 24, null, VIOLET, 2); c.restore(); type(c, IDEAS[k], 68, 42, 30, 650, INK, 0); } })); if (k % 2 === 0) sfx(t + .05, 'pop', .14, 1.1 + (k % 5) * .07); }

/* ---------- E1 · a team of o's: Mo is the one ---------- */
const e1 = caption(S, E1, 'He’s the best team member', [43, 44, 45, 46, 47], 760), e2 = caption(S, E1, 'you’ll ever find.', [48, 49, 50], 834, { z0: 150 });
const TX = i => E1[0] + 540 + (i - 3) * 140, TY = E1[1] + 1000, team = [0, 1, 2, 4, 5, 6].map(i => S.plate({ w: 110, h: 110, x: TX(i), y: TY, th: 26, side: SIDE, gloss: .10, den: 2.4, on: [17.9, 99], tint: t => [.80, .80, .82, .8 * E.glide((t - T0(45)) / .5)], z: track(0).to(T0(45), .6, -21, E.glide), draw: c => circ(c, 55, 55, 49, null, INK, 12) }));

/* ---------- E2 · "hire": he stands on a lime disc ---------- */
const e3 = caption(S, E2, 'The best', [51, 52], 560), e4 = caption(S, E2, 'you’ll ever make.', [54, 55, 56], 930);
const hire = bigWord(S, E2, 'hire', 640, 260); hire.forEach((p, i) => put(p, drop(T0(53) - .28 + i * .035, 760, 0, .64)));
const HIRED = T0(53) + .10, disc = put(S.plate({ w: 380, h: 380, x: E2[0] + 540, y: E2[1] + 1290, th: 30, side: LIME_E, gloss: .03, den: 1.6, draw: c => circ(c, 190, 190, 187.5, LIME, LIME_E, 5) }), rise(HIRED - .05, 30, .6)); sfx(HIRED, 'check', .5, 1);

/* ---------- F · "below", "today." ---------- */
const f1 = caption(S, F1, 'Click the link below', [57, 58, 59, 60], 560), f2 = caption(S, F1, 'to get started', [61, 62, 63], 634, { z0: 150 }), TOD = T0(64) - .08;
const today = bigWord(S, F1, 'today.', 760, 240); today.forEach((p, i) => put(p, rise(TOD - .20 + i * .03, p.th, .5))); today[1].on = [99, 99]; const oT = today.oAt(1);

/* ---------- G · the wordmark ---------- */
const WM = 26.12, wt = S.measure('personaos', { size: 128, weight: 700, ls: -.045 }), wx = G[0] + 540 - (104 + 55 + wt) / 2, wy = G[1] + 884;
const mark = S.plate({ w: 104, h: 104, x: wx + 52, y: wy + 59, th: 20, side: '#4322B4', gloss: .08, den: 2.6, draw: c => { c.translate(52, 52); c.save(); c.scale(52, 52); c.fillStyle = VIOLET; c.fill(new Path2D(ASTROID)); c.restore(); } });
const word = S.text('personaos', { size: 128, weight: 700, ls: -.045, left: wx + 159, top: wy, split: 'char', th: 18, side: SIDE, gloss: .09, den: 2.4 });
[mark, ...word].forEach((p, i) => put(p, rise(WM - .58 + i * .028, p.th, .6))); const wmTop = wy + (.864 - .546) * 128;
sfx(WM, 'bloop', .4); sfx(WM + .05, 'shimmer', .5);

/* ---------- Mo ---------- */
const l1 = adl.left, r1 = adl.right, l2 = ads.left, r2 = ads.right, y1 = C1[1] + 820 + .591 * 84, y2 = C1[1] + 930 + .591 * 44, fly = beta(3, 3), far = beta(2, 3);
const slot = ([c, r, t], i) => { const p = i ? HOPS[i - 1][2] : t - .62; return [p + (i ? .02 : 0), t, SX(c), SY(r), 58, { arc: i ? (i === 5 ? 330 : 190) : 170, z: 18, e: i ? E.lin : beta(2, 2) }]; };
const mo = performer([o0.x, o0.y, 26, -30], [
  [WAKE, WAKE + .5, o0.x, o0.y, o0.r * 1.1, { e: E.settle }],
  [3.34, T0(8) + .04, oM.x, oM.y, oM.r, { arc: 330, e: beta(2, 3) }],
  [T1(8) + .22, T0(11) - .02, oG.x, oG.y, oG.r, { arc: 420, e: beta(2, 2) }],
  [T1(15) + .20, WR[0], l1 - 50, y1, 48, { arc: 420, e: beta(2, 4) }],
  [WR[0], WR[1], r1 + 46, y1, 48, { e: E.soft }], [WR[1], WR[2], l2 - 40, y2, 35, { arc: 150, e: E.soft }], [WR[2], WR[3], r2 + 36, y2, 35, { e: E.soft }],
  ...HOPS.map(slot),
  [12.36, 13.44, RC[0], RC[1], 140, { arc: 480, e: beta(2, 4) }],
  [T1(32) + .08, 15.16, D2[0] + 540, D2[1] + 1330, 115, { arc: 420, e: beta(2, 2) }],
  [SIT - .42, SIT, D2[0] + 540, topR - 101, 115, { arc: 300, z: 0, e: beta(2, 2) }], [SIT, SIT + .34, D2[0] + 540, topR - 31, 115, { e: E.settle }], [SIT + .34, 16.16, D2[0] + 540, topR - 14, 115, { e: E.soft }],
  [16.17, 16.86, ...MD3, 130, { arc: 380, e: beta(2, 2) }],
  [18.16, 19.44, TX(3), TY, 55, { arc: 620, e: beta(2, 2) }], [T0(45), T0(45) + .5, TX(3), TY, 75, { e: E.settle }],
  [T1(50) + .08, T0(53) - .02, E2[0] + 540, E2[1] + 1290, 120, { arc: 460, e: beta(2, 2) }], [HIRED - .05, HIRED + .5, E2[0] + 540, E2[1] + 1290, 120, { z: 30, e: E.settle }],
  [T1(56) + .06, 23.72, F1[0] + 540, F1[1] + 1210, 105, { arc: 420, e: beta(2, 2) }],
  [T0(60) - .12, T0(60) + .22, F1[0] + 540, F1[1] + 1600, 95, { arc: 200, e: beta(2, 2) }],
  [TOD - .24, TOD + .16, oT.x, oT.y, oT.r, { arc: 260, e: beta(2, 2) }],
  [25.44, WM, G[0] + 540, wmTop - 63, 75, { arc: 420, e: beta(2, 2) }],
  [WM + .34, WM + 1.02, G[0] + 1500, G[1] + 150, 75, { arc: 200, z: 1900, e: beta(2, 1) }],
], { life: [WAKE, WM + 1.02],
  gaze: [[0, 0, 0], [WAKE + .36, .7, -.1], [3.9, 0, 0], [T1(8) + .02, 0, .7], [5.5, 0, 0], [T0(12), 0, .45], [T1(15) + .12, .85, .1], [8.6, .5, .1], [9.7, 0, .7], [12.2, -.6, .4], [13.2, 0, 0], [T1(32) + .02, 0, .7], [T0(33) - .06, 0, -.7], [SIT, 0, .1], [16.12, -.7, .1], [16.8, 0, 0], [18.05, 0, .7], [19.4, 0, 0], [T1(50), .7, 0], [21.7, 0, 0], [T0(54), 0, -.35], [T1(56), 0, .7], [23.7, 0, -.2], [T0(60) - .2, 0, .8], [TOD - .3, 0, -.6], [25.2, 0, 0], [25.36, .7, 0], [WM - .05, 0, .1], [WM + .28, .6, -.5]],
  blink: [WAKE + .22, 6.1, 9.8, 13.05, T1(32) - .1, 17.0, T0(46) + .3, T0(55), T1(64) + .02], shake: [[SIT + .22, SIT + .86]],
  happy: [[T1(15) - .25, T1(15) + .2], [T1(28) - .2, 12.35], [T0(42) - .02, 18.1], [T0(49), T1(50) + .05], [HIRED, T1(56) + .02], [END - .1, END + .1], [WM + .02, WM + .32]] });
[3.44, T1(8) + .24, T1(15) + .32, 12.44, 14.5, 16.22, 18.18, 21.12, 23.02, 25.46].forEach(t => sfx(t + .1, 'swish', .22, .4)); HOPS.forEach((h, i) => sfx(h[2], 'pop', .16, .8 + i * .05));
S.mo = mo;
/* the ink appears behind him as he passes */
const inkTo = (p, a, b) => { p.clip = t => [-1e5, -1e5, (t >= b ? 1e5 : t < a ? -1e5 : mo(t).x - mo(t).r * .3 - p.x), 1e5]; }; inkTo(adl, WR[0], WR[1]); inkTo(ads, WR[2], WR[3]);

/* what the camera has left behind lets go of the page */
gone([a1, a2], 3.5, .5); gone([M[0]], 5.0); gone([gr, b2], 8.05); gone([c1, c1b, adl, ads, rows], 10.0, .3); gone([slots, fills, cnt, c2a, c2b], 13.0); gone([ring, d1, n247], 14.75, .35); gone([raise, d2], 16.75); gone([ideas], 18.75); gone([team, e1, e2], 21.65, .4); gone([hire, disc, e3, e4], 23.5, .35); gone([today, f1, f2], 26.0, .35);

/* ---------- the camera ---------- */
const at = (s, x = 540, y = 960) => ({ x: s[0] + x, y: s[1] + y });
const cam = rig({ ...at(A, 382, 676), d: .30, yaw: -34, pitch: 46, roll: -7, A: 22, fz: 8 });
const fly2 = whip, hold = (a, b, o) => cam.move(a, b - a, o, E.soft, 0);                                 // travel; the slow orbit that never lets a hold go flat
cam.move(-.12, 2.0, { ...at(A, 540, 900), d: .90, yaw: 7, pitch: 7, roll: 0, A: 16, fz: 20 }, whip);     // open on the first word, close and low, and rise to the front of "money"
cam.move(1.62, 2.1, { ...at(A, 496, 880), d: .70, yaw: -9, pitch: 10 }, E.glide);                              // lean in on the o that stayed
cam.move(3.14, 1.22, { ...at(B1), d: .97, yaw: 8, pitch: 4 }, fly2); cam.yaw.by(3.2, .8, -26).by(3.75, 1.1, 26); cam.roll.by(3.2, .7, 5).by(3.7, 1.0, -5);
cam.move(T1(8) + .10, 1.15, { ...at(B2, 540, 935), d: .90, yaw: 11, pitch: 6 }, fly2); cam.pitch.by(4.5, .7, -22).by(5.0, .95, 22);
hold(5.35, 7.75, { d: .82, yaw: -12, pitch: 9 });
cam.move(T1(15) + .16, 1.4, { ...at(C1, 480, 800), d: .72, yaw: -15, pitch: 16 }, fly2); cam.roll.by(7.35, .8, 6).by(7.95, .9, -6);
cam.move(WR[0] - .05, .95, { x: C1[0] + 560 }, E.glide); cam.move(8.62, 1.15, { ...at(C1, 540, 965), d: .97, yaw: 7, pitch: 6 }, E.glide);
cam.move(9.55, 1.18, { ...at(C2, 540, 1000), d: .80, yaw: 0 }, fly2); cam.pitch.to(9.6, .95, 38, E.glide); cam.yaw.by(9.7, .9, -16).by(10.45, 1.6, 21); cam.A.by(9.7, .8, 12).by(10.8, 1.1, -12);
cam.move(10.72, 1.6, { ...at(C2, 540, 1035), d: .98, pitch: 7 }, E.glide); hold(11.7, 12.9, { yaw: -5 });
cam.move(12.22, 1.45, { ...at(D1, 540, 985), d: .90, yaw: 9, pitch: 4 }, fly2); cam.roll.by(12.2, .9, -12).by(12.75, 1.3, 12); cam.yaw.by(12.2, .9, 22).by(12.75, 1.4, -22); cam.pitch.by(12.4, .8, 22).by(13.0, 1.3, -22);
hold(13.3, 14.8, { yaw: -9, d: .85 });
cam.move(T1(32) - .02, 1.05, { ...at(D2, 540, 900), d: .92, yaw: -10, pitch: 8 }, fly2); cam.pitch.by(14.35, .6, -20).by(14.75, .85, 20); hold(15.0, 16.6, { d: .82, yaw: 9, pitch: 12 });
cam.move(16.06, 1.05, { ...at(D3, 540, 1000), d: .94, yaw: -9, pitch: 7 }, fly2); cam.yaw.by(16.0, .7, 20).by(16.5, 1.1, -20); hold(16.8, 18.5, { d: .86, yaw: 11 }); cam.A.by(16.6, .5, 8).by(18.1, .6, -8);
cam.move(17.98, 1.6, { ...at(E1, 540, 930), d: .95, yaw: 9, pitch: 7 }, fly2); cam.yaw.by(17.95, .95, 26).by(18.6, 1.2, -26); cam.pitch.by(17.95, .95, 30).by(18.6, 1.2, -30); cam.A.by(18.0, .6, 12).by(19.0, .7, -12);
hold(19.4, 21.5, { d: .92, yaw: -9, pitch: 11 });
cam.move(T1(50) + .0, 1.1, { ...at(E2, 540, 985), d: .93, yaw: 10, pitch: 14 }, fly2); cam.yaw.by(21.0, .7, -20).by(21.45, 1.1, 20); hold(21.9, 23.5, { d: .84, pitch: 17, yaw: -8 });
cam.move(T1(56) - .02, 1.05, { ...at(F1, 540, 1030), d: .98, yaw: -8, pitch: 6 }, fly2); cam.pitch.by(22.95, .6, -20).by(23.35, .9, 20); cam.move(23.95, 1.75, { ...at(F1, 540, 850), d: .84, yaw: 5, pitch: 9 }, E.glide);
cam.move(25.34, 1.25, { ...at(G, 540, 930), d: .92, yaw: 0, pitch: 0 }, fly2); cam.yaw.by(25.3, .7, -26).by(25.75, 1.05, 26); cam.pitch.by(25.3, .7, 18).by(25.75, 1.05, -18);
cam.move(26.35, 1.25, { d: 1.0 }, beta(2, 4));
S.cam = knock(cam, [[T0(3) + .06, .8], [T0(8) + .04, 1], [T0(11), .6], [T0(30) + .1, 1], [SIT, 1], [T0(42) + .05, .7], [HIRED, .9], [TOD + .16, .7], [WM, .6]]);
window.FILM = { dur: DUR, fps: 60, stage: S, cues }; playInBrowser(FILM);
})();
